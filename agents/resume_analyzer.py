"""
Resume Analyzer Agent - Extracts and structures resume data
"""

from crewai import Agent, Task
from utils.groq_client import GroqClient
from utils.prompts import PromptTemplates


class ResumeAnalyzerAgent:
    """Agent for analyzing and extracting information from resumes"""
    
    def __init__(self, groq_client: GroqClient):
        self.groq_client = groq_client
        self.agent_role = "Resume Analysis Specialist"
        self.agent_goal = "Extract and structure key information from resumes accurately"
    
    def analyze_resume(self, resume_text, job_role="Not specified"):
        try:
            prompt = PromptTemplates.get_resume_analysis_prompt(
                resume_text=resume_text,
                job_role=job_role
            )
            
            analysis = self.groq_client.get_structured_response(
                system_prompt=PromptTemplates.HR_ASSISTANT_SYSTEM,
                user_prompt=prompt,
                temperature=0.3,
                max_tokens=2048
            )
            
            return {
                'status': 'success',
                'analysis': analysis,
                'job_role': job_role
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'analysis': None
            }
    
    def batch_analyze(self, resumes_data, job_role="Not specified"):
        results = []
        
        for idx, resume in enumerate(resumes_data):
            print(f"Analyzing resume {idx + 1}/{len(resumes_data)}: {resume.get('name', 'Unknown')}")
            
            analysis_result = self.analyze_resume(
                resume_text=resume.get('text', ''),
                job_role=job_role
            )
            
            results.append({
                'resume_name': resume.get('name', f'Resume_{idx + 1}'),
                'resume_id': resume.get('id', idx),
                **analysis_result
            })
        
        return results
    
    def extract_key_skills(self, resume_text):
        try:
            prompt = f"""Extract key technical and soft skills from this resume:

{resume_text}

Return only a comma-separated list."""
            
            response = self.groq_client.get_structured_response(
                system_prompt="You are a skill extraction specialist.",
                user_prompt=prompt,
                temperature=0.2,
                max_tokens=500
            )
            
            skills = [skill.strip() for skill in response.split(',')]
            return skills
            
        except Exception as e:
            return []