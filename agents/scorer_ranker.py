"""
Scorer & Ranker Agent - Evaluates and ranks candidates
"""

import re
from utils.groq_client import GroqClient
from utils.prompts import PromptTemplates


class ScorerRankerAgent:
    """Agent for scoring and ranking candidates"""
    
    def __init__(self, groq_client: GroqClient):
        self.groq_client = groq_client
        self.agent_role = "Candidate Evaluation Specialist"
    
    def score_candidate(self, resume_text, job_role, job_requirements="Standard requirements"):
        try:
            prompt = PromptTemplates.get_scoring_prompt(
                resume_text=resume_text,
                job_role=job_role,
                job_requirements=job_requirements
            )
            
            scoring_result = self.groq_client.get_structured_response(
                system_prompt=PromptTemplates.HR_ASSISTANT_SYSTEM,
                user_prompt=prompt,
                temperature=0.4,
                max_tokens=2048
            )
            
            score = self._extract_total_score(scoring_result)
            
            return {
                'status': 'success',
                'score': score,
                'detailed_scoring': scoring_result,
                'job_role': job_role
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'score': 0,
                'detailed_scoring': None
            }
    
    def batch_score(self, resumes_data, job_role, job_requirements="Standard requirements"):
        results = []
        
        for idx, resume in enumerate(resumes_data):
            print(f"Scoring candidate {idx + 1}/{len(resumes_data)}: {resume.get('name', 'Unknown')}")
            
            score_result = self.score_candidate(
                resume_text=resume.get('text', ''),
                job_role=job_role,
                job_requirements=job_requirements
            )
            
            results.append({
                'resume_name': resume.get('name', f'Resume_{idx + 1}'),
                'resume_id': resume.get('id', idx),
                **score_result
            })
        
        return results
    
    def rank_candidates(self, scored_candidates, job_role, job_requirements="Standard requirements"):
        try:
            sorted_candidates = sorted(
                scored_candidates,
                key=lambda x: x.get('score', 0),
                reverse=True
            )
            
            candidates_summary = self._format_candidates_for_ranking(sorted_candidates)
            
            prompt = PromptTemplates.get_ranking_prompt(
                candidates_data=candidates_summary,
                job_role=job_role,
                job_requirements=job_requirements
            )
            
            ranking_analysis = self.groq_client.get_structured_response(
                system_prompt=PromptTemplates.HR_ASSISTANT_SYSTEM,
                user_prompt=prompt,
                temperature=0.4,
                max_tokens=2048
            )
            
            for idx, candidate in enumerate(sorted_candidates):
                candidate['rank'] = idx + 1
                candidate['ranking_tier'] = self._get_ranking_tier(idx + 1, len(sorted_candidates))
            
            return {
                'status': 'success',
                'ranked_candidates': sorted_candidates,
                'ranking_analysis': ranking_analysis,
                'total_candidates': len(sorted_candidates)
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'ranked_candidates': scored_candidates,
                'ranking_analysis': None
            }
    
    def _extract_total_score(self, scoring_text):
        patterns = [
            r'total score[:\s]+(\d+)',
            r'overall score[:\s]+(\d+)',
            r'final score[:\s]+(\d+)',
            r'score[:\s]+(\d+)/100',
            r'(\d+)/100'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, scoring_text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        return 50
    
    def _format_candidates_for_ranking(self, candidates):
        formatted = []
        for idx, candidate in enumerate(candidates):
            formatted.append(f"""
Candidate {idx + 1}: {candidate.get('resume_name', 'Unknown')}
Score: {candidate.get('score', 0)}/100
Summary: {candidate.get('detailed_scoring', 'No details')[:300]}...
""")
        return "\n".join(formatted)
    
    def _get_ranking_tier(self, rank, total):
        if rank == 1:
            return "Top Candidate"
        elif rank <= max(2, total * 0.2):
            return "Strong Candidate"
        elif rank <= max(3, total * 0.5):
            return "Good Candidate"
        else:
            return "Moderate Candidate"
    
    def compare_candidates(self, candidate_ids, candidates_data):
        try:
            selected = [c for c in candidates_data if c.get('resume_id') in candidate_ids]
            
            if len(selected) < 2:
                return {
                    'status': 'error',
                    'error': 'Need at least 2 candidates to compare'
                }
            
            comparison_data = "\n\n".join([
                f"Candidate: {c.get('resume_name')}\nScore: {c.get('score')}\n{c.get('detailed_scoring', '')[:500]}"
                for c in selected
            ])
            
            prompt = f"""Compare these candidates side-by-side:

{comparison_data}

Provide:
1. Key differentiators
2. Strengths and weaknesses of each
3. Best fit scenarios
4. Final recommendation"""
            
            comparison = self.groq_client.get_structured_response(
                system_prompt=PromptTemplates.HR_ASSISTANT_SYSTEM,
                user_prompt=prompt,
                temperature=0.4,
                max_tokens=1500
            )
            
            return {
                'status': 'success',
                'comparison': comparison,
                'candidates_compared': [c.get('resume_name') for c in selected]
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }