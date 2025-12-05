"""
Interview Generator Agent - Creates targeted interview questions
"""

from utils.groq_client import GroqClient
from utils.prompts import PromptTemplates


class InterviewGeneratorAgent:
    """Agent for generating interview questions"""
    
    def __init__(self, groq_client: GroqClient):
        """
        Initialize Interview Generator Agent
        
        Args:
            groq_client: Instance of GroqClient for LLM calls
        """
        self.groq_client = groq_client
        self.agent_role = "Interview Question Specialist"
    
    def generate_interview_questions(self, candidate_summary, job_role, 
                                    interview_type="Technical and Behavioral"):
        """
        Generate comprehensive interview questions for a candidate
        
        Args:
            candidate_summary: Summary of candidate's background
            job_role: Target job role
            interview_type: Type of interview (Technical/Behavioral/Both)
            
        Returns:
            Dict with interview questions and guide
        """
        try:
            prompt = PromptTemplates.get_interview_questions_prompt(
                candidate_summary=candidate_summary,
                job_role=job_role,
                interview_type=interview_type
            )
            
            questions = self.groq_client.get_structured_response(
                system_prompt=PromptTemplates.HR_ASSISTANT_SYSTEM,
                user_prompt=prompt,
                temperature=0.6,  # Higher for more creative questions
                max_tokens=2500
            )
            
            return {
                'status': 'success',
                'questions': questions,
                'job_role': job_role,
                'interview_type': interview_type
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'questions': None
            }
    
    def generate_technical_questions(self, skills, experience_level, job_role):
        """
        Generate technical questions based on skills
        
        Args:
            skills: List of technical skills
            experience_level: Junior/Mid/Senior
            job_role: Target job role
            
        Returns:
            List of technical questions
        """
        try:
            skills_str = ", ".join(skills[:10])  # Limit to top 10 skills
            
            prompt = f"""Generate 7 technical interview questions for a {experience_level} {job_role} candidate with these skills: {skills_str}

For each question provide:
1. The question
2. What skill/knowledge it tests
3. Expected answer indicators
4. Follow-up question

Make questions progressively challenging."""
            
            questions = self.groq_client.get_structured_response(
                system_prompt="You are a technical interview specialist.",
                user_prompt=prompt,
                temperature=0.6,
                max_tokens=2000
            )
            
            return {
                'status': 'success',
                'questions': questions
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def generate_behavioral_questions(self, job_role, focus_areas=None):
        """
        Generate behavioral interview questions
        
        Args:
            job_role: Target job role
            focus_areas: List of specific areas to focus on
            
        Returns:
            List of behavioral questions
        """
        try:
            focus = ", ".join(focus_areas) if focus_areas else "general competencies"
            
            prompt = f"""Generate 7 behavioral interview questions for a {job_role} position focusing on: {focus}

Use the STAR method framework. For each question provide:
1. The question
2. What competency it assesses
3. Red flags to watch for
4. Green flags (good answer indicators)

Include questions about:
- Problem-solving
- Team collaboration
- Conflict resolution
- Leadership/initiative
- Adaptability"""
            
            questions = self.groq_client.get_structured_response(
                system_prompt="You are a behavioral interview specialist.",
                user_prompt=prompt,
                temperature=0.6,
                max_tokens=2000
            )
            
            return {
                'status': 'success',
                'questions': questions
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def generate_situational_questions(self, job_role, company_context=""):
        """
        Generate situational/scenario-based questions
        
        Args:
            job_role: Target job role
            company_context: Company-specific context
            
        Returns:
            List of situational questions
        """
        try:
            context = f"\nCompany Context: {company_context}" if company_context else ""
            
            prompt = f"""Generate 5 situational interview questions for a {job_role} position.{context}

For each scenario provide:
1. The situation/scenario
2. What you're evaluating
3. Key decision points to assess
4. Sample approach indicators

Make scenarios realistic and role-specific."""
            
            questions = self.groq_client.get_structured_response(
                system_prompt="You are a situational interview specialist.",
                user_prompt=prompt,
                temperature=0.7,
                max_tokens=1800
            )
            
            return {
                'status': 'success',
                'questions': questions
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def generate_custom_questions(self, criteria, job_role, num_questions=5):
        """
        Generate custom questions based on specific criteria
        
        Args:
            criteria: Description of what to focus on
            job_role: Target job role
            num_questions: Number of questions to generate
            
        Returns:
            Custom interview questions
        """
        try:
            prompt = f"""Generate {num_questions} interview questions for a {job_role} position based on these criteria:

{criteria}

For each question provide:
1. The question
2. Assessment objective
3. Evaluation criteria"""
            
            questions = self.groq_client.get_structured_response(
                system_prompt=PromptTemplates.HR_ASSISTANT_SYSTEM,
                user_prompt=prompt,
                temperature=0.6,
                max_tokens=1500
            )
            
            return {
                'status': 'success',
                'questions': questions
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }