"""
HR Assistant Orchestrator - Main coordinator for all agents
"""

from utils.groq_client import GroqClient
from utils.prompts import PromptTemplates
from .resume_analyzer import ResumeAnalyzerAgent
from .scorer_ranker import ScorerRankerAgent
from .interview_generator import InterviewGeneratorAgent


class HRAssistantOrchestrator:
    """Main orchestrator coordinating all HR assistant agents"""
    
    def __init__(self, groq_api_key):
        """
        Initialize HR Assistant with all agents
        
        Args:
            groq_api_key: Groq API key
        """
        self.groq_client = GroqClient(api_key=groq_api_key)
        
        # Initialize all agents
        self.resume_analyzer = ResumeAnalyzerAgent(self.groq_client)
        self.scorer_ranker = ScorerRankerAgent(self.groq_client)
        self.interview_generator = InterviewGeneratorAgent(self.groq_client)
        
        # State management
        self.resumes_data = []
        self.analyzed_resumes = []
        self.scored_candidates = []
        self.ranked_candidates = None
        self.conversation_history = []
        self.current_job_role = "Not specified"
        self.job_requirements = "Standard requirements"
    
    def add_resumes(self, resumes):
        """
        Add resumes to the system
        
        Args:
            resumes: List of dicts with 'name', 'text', 'id'
        """
        self.resumes_data.extend(resumes)
        return {
            'status': 'success',
            'message': f'Added {len(resumes)} resume(s)',
            'total_resumes': len(self.resumes_data)
        }
    
    def clear_resumes(self):
        """Clear all resumes and reset state"""
        self.resumes_data = []
        self.analyzed_resumes = []
        self.scored_candidates = []
        self.ranked_candidates = None
        return {'status': 'success', 'message': 'All resumes cleared'}
    
    def set_job_role(self, job_role, requirements=""):
        """Set the target job role and requirements"""
        self.current_job_role = job_role
        if requirements:
            self.job_requirements = requirements
        return {
            'status': 'success',
            'job_role': self.current_job_role
        }
    
    def analyze_all_resumes(self):
        """Analyze all uploaded resumes"""
        if not self.resumes_data:
            return {
                'status': 'error',
                'message': 'No resumes to analyze'
            }
        
        self.analyzed_resumes = self.resume_analyzer.batch_analyze(
            self.resumes_data,
            self.current_job_role
        )
        
        return {
            'status': 'success',
            'message': f'Analyzed {len(self.analyzed_resumes)} resume(s)',
            'analyses': self.analyzed_resumes
        }
    
    def score_all_candidates(self):
        """Score all candidates"""
        if not self.resumes_data:
            return {
                'status': 'error',
                'message': 'No resumes to score'
            }
        
        self.scored_candidates = self.scorer_ranker.batch_score(
            self.resumes_data,
            self.current_job_role,
            self.job_requirements
        )
        
        return {
            'status': 'success',
            'message': f'Scored {len(self.scored_candidates)} candidate(s)',
            'scores': self.scored_candidates
        }
    
    def rank_all_candidates(self):
        """Rank all scored candidates"""
        if not self.scored_candidates:
            # Score first if not done
            score_result = self.score_all_candidates()
            if score_result['status'] == 'error':
                return score_result
        
        ranking_result = self.scorer_ranker.rank_candidates(
            self.scored_candidates,
            self.current_job_role,
            self.job_requirements
        )
        
        if ranking_result['status'] == 'success':
            self.ranked_candidates = ranking_result
        
        return ranking_result
    
    def generate_interview_for_candidate(self, candidate_id, interview_type="Technical and Behavioral"):
        """
        Generate interview questions for specific candidate
        
        Args:
            candidate_id: ID of the candidate
            interview_type: Type of interview
        """
        # Find candidate
        candidate = next(
            (c for c in self.analyzed_resumes if c.get('resume_id') == candidate_id),
            None
        )
        
        if not candidate:
            return {
                'status': 'error',
                'message': 'Candidate not found'
            }
        
        candidate_summary = candidate.get('analysis', 'No analysis available')
        
        return self.interview_generator.generate_interview_questions(
            candidate_summary=candidate_summary,
            job_role=self.current_job_role,
            interview_type=interview_type
        )
    
    def chat(self, user_message):
        """
        Handle general chat queries
        
        Args:
            user_message: User's message/query
            
        Returns:
            AI response
        """
        try:
            # Build conversation context
            conv_history = "\n".join([
                f"User: {msg['user']}\nAssistant: {msg['assistant']}"
                for msg in self.conversation_history[-5:]  # Last 5 exchanges
            ])
            
            # Check if query is task-specific
            task_keywords = {
                'analyze': self._handle_analyze_request,
                'score': self._handle_score_request,
                'rank': self._handle_rank_request,
                'interview': self._handle_interview_request,
                'compare': self._handle_compare_request
            }
            
            user_lower = user_message.lower()
            for keyword, handler in task_keywords.items():
                if keyword in user_lower:
                    response = handler(user_message)
                    self._add_to_history(user_message, response)
                    return response
            
            # General chat
            prompt = PromptTemplates.get_chat_prompt(
                user_query=user_message,
                resume_count=len(self.resumes_data),
                job_role=self.current_job_role,
                conversation_history=conv_history
            )
            
            response = self.groq_client.get_structured_response(
                system_prompt=PromptTemplates.HR_ASSISTANT_SYSTEM,
                user_prompt=prompt,
                temperature=0.7,
                max_tokens=1500
            )
            
            self._add_to_history(user_message, response)
            return response
            
        except Exception as e:
            return f"Error processing message: {str(e)}"
    
    def _handle_analyze_request(self, message):
        """Handle analyze request"""
        result = self.analyze_all_resumes()
        if result['status'] == 'success':
            return f"✅ Successfully analyzed {len(self.analyzed_resumes)} resumes for the role of {self.current_job_role}."
        return f"❌ Error: {result.get('message', 'Unknown error')}"
    
    def _handle_score_request(self, message):
        """Handle score request"""
        result = self.score_all_candidates()
        if result['status'] == 'success':
            top_3 = sorted(
                self.scored_candidates,
                key=lambda x: x.get('score', 0),
                reverse=True
            )[:3]
            
            scores_text = "\n".join([
                f"{i+1}. {c['resume_name']}: {c.get('score', 0)}/100"
                for i, c in enumerate(top_3)
            ])
            
            return f"✅ Scored {len(self.scored_candidates)} candidates.\n\nTop 3:\n{scores_text}"
        return f"❌ Error: {result.get('message', 'Unknown error')}"
    
    def _handle_rank_request(self, message):
        """Handle rank request"""
        result = self.rank_all_candidates()
        if result['status'] == 'success':
            return f"✅ Ranked {result['total_candidates']} candidates.\n\n{result['ranking_analysis'][:500]}..."
        return f"❌ Error: {result.get('error', 'Unknown error')}"
    
    def _handle_interview_request(self, message):
        """Handle interview generation request"""
        if not self.analyzed_resumes:
            return "Please analyze resumes first before generating interview questions."
        
        # Generate for top candidate
        top_candidate = self.ranked_candidates['ranked_candidates'][0] if self.ranked_candidates else self.analyzed_resumes[0]
        
        result = self.generate_interview_for_candidate(
            candidate_id=top_candidate.get('resume_id')
        )
        
        if result['status'] == 'success':
            return f"✅ Generated interview questions for {top_candidate.get('resume_name')}:\n\n{result['questions'][:800]}..."
        return f"❌ Error: {result.get('error', 'Unknown error')}"
    
    def _handle_compare_request(self, message):
        """Handle comparison request"""
        if len(self.scored_candidates) < 2:
            return "Need at least 2 scored candidates to compare."
        
        # Compare top 2
        top_2_ids = [c['resume_id'] for c in sorted(
            self.scored_candidates,
            key=lambda x: x.get('score', 0),
            reverse=True
        )[:2]]
        
        result = self.scorer_ranker.compare_candidates(top_2_ids, self.scored_candidates)
        
        if result['status'] == 'success':
            return f"✅ Comparison:\n\n{result['comparison']}"
        return f"❌ Error: {result.get('error', 'Unknown error')}"
    
    def _add_to_history(self, user_msg, assistant_msg):
        """Add exchange to conversation history"""
        self.conversation_history.append({
            'user': user_msg,
            'assistant': assistant_msg
        })
        
        # Keep only last 10 exchanges
        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]
    
    def get_summary(self):
        """Get current state summary"""
        return {
            'total_resumes': len(self.resumes_data),
            'analyzed': len(self.analyzed_resumes),
            'scored': len(self.scored_candidates),
            'ranked': self.ranked_candidates is not None,
            'job_role': self.current_job_role,
            'conversation_length': len(self.conversation_history)
        }