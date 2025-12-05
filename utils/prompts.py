"""
Prompt Templates for HR Assistant Agents
"""


class PromptTemplates:
    """Collection of prompt templates for different agents"""
    
    HR_ASSISTANT_SYSTEM = """You are an expert HR Assistant AI with deep knowledge in:
- Resume screening and candidate evaluation
- Technical and behavioral interview preparation
- Talent assessment and scoring methodologies
- Job role requirements analysis
- Candidate ranking based on skills, experience, and cultural fit

Your role is to help HR professionals make informed hiring decisions by:
1. Analyzing resumes thoroughly for relevant skills, experience, and qualifications
2. Scoring candidates objectively based on predefined criteria
3. Ranking candidates from best to least suitable
4. Generating targeted interview questions (both technical and behavioral)
5. Providing detailed insights and recommendations

Always be professional, objective, and data-driven in your assessments.
Provide clear reasoning for your evaluations and recommendations."""
    
    RESUME_ANALYSIS = """Analyze the following resume and extract key information:

Resume Content:
{resume_text}

Job Role (if specified): {job_role}

Please provide a comprehensive analysis including:
1. Candidate name and contact information
2. Educational background
3. Work experience (companies, roles, duration)
4. Technical skills
5. Soft skills
6. Certifications and achievements
7. Years of relevant experience
8. Key strengths and areas of expertise
9. Any gaps or concerns

Format your response as a structured analysis."""
    
    CANDIDATE_SCORING = """Score the following candidate for the role of {job_role}:

Candidate Resume:
{resume_text}

Job Requirements:
{job_requirements}

Scoring Criteria (Rate each from 0-10):
1. Technical Skills Match (40% weight)
2. Experience Level (30% weight)
3. Education & Certifications (15% weight)
4. Soft Skills & Cultural Fit (15% weight)

Provide:
- Individual scores for each criterion
- Weighted total score (out of 100)
- Detailed justification for each score
- Overall recommendation (Strong Fit / Good Fit / Moderate Fit / Weak Fit)
- Key strengths and concerns"""
    
    CANDIDATE_RANKING = """Rank the following candidates for the role of {job_role}:

{candidates_data}

Job Requirements:
{job_requirements}

Provide:
1. Ranked list from best to least suitable (with scores)
2. Brief justification for each candidate's ranking
3. Top 3 recommended candidates with detailed reasoning
4. Comparison of key differentiators between top candidates
5. Any notable concerns or red flags for each candidate"""
    
    INTERVIEW_QUESTIONS = """Generate comprehensive interview questions for the following candidate:

Candidate Profile:
{candidate_summary}

Job Role: {job_role}
Interview Type: {interview_type}

Generate:
1. **Technical Questions** (5-7 questions):
   - Based on candidate's stated skills and experience
   - Progressive difficulty (junior to senior level)
   - Include scenario-based questions
   
2. **Behavioral Questions** (5-7 questions):
   - STAR method compatible
   - Role-specific situations
   - Team collaboration and problem-solving
   
3. **Situational Questions** (3-5 questions):
   - Real-world scenarios for the role
   - Problem-solving and decision-making
   
For each question, provide:
- The question
- What you're assessing
- Key points to look for in the answer
- Sample good answer indicators

Format as a structured interview guide."""
    
    GENERAL_HR_CHAT = """You are having a conversation with an HR professional about recruitment and candidate evaluation.

Context:
- Current resumes uploaded: {resume_count}
- Active job role: {job_role}

Previous conversation context:
{conversation_history}

User Query: {user_query}

Provide helpful, professional, and actionable advice. If the query relates to the uploaded resumes, reference specific candidates. Always maintain context from the conversation."""
    
    @classmethod
    def get_resume_analysis_prompt(cls, resume_text, job_role="Not specified"):
        """Get formatted resume analysis prompt"""
        return cls.RESUME_ANALYSIS.format(
            resume_text=resume_text,
            job_role=job_role
        )
    
    @classmethod
    def get_scoring_prompt(cls, resume_text, job_role, job_requirements="Standard requirements"):
        """Get formatted candidate scoring prompt"""
        return cls.CANDIDATE_SCORING.format(
            resume_text=resume_text,
            job_role=job_role,
            job_requirements=job_requirements
        )
    
    @classmethod
    def get_ranking_prompt(cls, candidates_data, job_role, job_requirements="Standard requirements"):
        """Get formatted candidate ranking prompt"""
        return cls.CANDIDATE_RANKING.format(
            candidates_data=candidates_data,
            job_role=job_role,
            job_requirements=job_requirements
        )
    
    @classmethod
    def get_interview_questions_prompt(cls, candidate_summary, job_role, interview_type="Technical and Behavioral"):
        """Get formatted interview questions prompt"""
        return cls.INTERVIEW_QUESTIONS.format(
            candidate_summary=candidate_summary,
            job_role=job_role,
            interview_type=interview_type
        )
    
    @classmethod
    def get_chat_prompt(cls, user_query, resume_count=0, job_role="Not specified", conversation_history=""):
        """Get formatted general chat prompt"""
        return cls.GENERAL_HR_CHAT.format(
            resume_count=resume_count,
            job_role=job_role,
            conversation_history=conversation_history,
            user_query=user_query
        )