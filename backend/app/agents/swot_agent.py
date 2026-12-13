"""
Enhanced SWOT Agent - Comprehensive Interview Analysis

Generates detailed analysis including:
1. Client Expectations Analysis (from JD + question patterns)
2. Performance vs Expectations Gap Analysis
3. Traditional SWOT with evidence
4. Interview Success Prediction (probability of clearing real interview)
5. Personalized Improvement Roadmap
"""
from app.agents.base import BaseAgent
from typing import Dict, Any, List, Optional
import json
import re


class SwotAgent(BaseAgent):
    """
    Enhanced SWOT Analysis Agent with Client Expectations and Success Prediction.
    
    Analysis Components:
    - Client Expectations: What the client is looking for based on JD and question patterns
    - Performance Analysis: How candidate performed against expectations
    - Gap Analysis: Where candidate fell short vs exceeded expectations
    - SWOT: Traditional analysis with evidence
    - Success Prediction: Probability of clearing real interview
    - Improvement Roadmap: Specific areas to work on
    """
    
    def __init__(self, llm_service, vector_service=None):
        super().__init__(llm_service)
        self.vector_service = vector_service
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive SWOT analysis with success prediction.
        
        Args:
            context: Contains interview_history, scores, role, JD, client expectations, etc.
        
        Returns:
            Complete enhanced SWOT analysis
        """
        interview_history = context.get("interview_history", [])
        role = context.get("role", "Software Engineer")
        skills = context.get("skills", [])
        client = context.get("client_name", "Company")
        job_description = context.get("job_description", "")
        experience_level = context.get("experience_level", "mid")
        evaluations = context.get("evaluations", [])
        
        # Step 1: Extract client expectations from JD and question patterns
        client_expectations = await self._analyze_client_expectations(
            job_description=job_description,
            role=role,
            skills=skills,
            client=client,
            experience_level=experience_level,
            interview_history=interview_history
        )
        
        # Step 2: Calculate performance metrics
        performance_metrics = self._calculate_performance_metrics(
            evaluations=evaluations,
            interview_history=interview_history
        )
        
        # Step 3: Analyze gaps between expectations and performance
        gap_analysis = self._analyze_gaps(
            expectations=client_expectations,
            performance=performance_metrics,
            interview_history=interview_history
        )
        
        # Step 4: Generate comprehensive SWOT with prediction
        swot_result = await self._generate_enhanced_swot(
            interview_history=interview_history,
            role=role,
            skills=skills,
            client=client,
            job_description=job_description,
            experience_level=experience_level,
            client_expectations=client_expectations,
            performance_metrics=performance_metrics,
            gap_analysis=gap_analysis
        )
        
        return swot_result
    
    async def _analyze_client_expectations(
        self,
        job_description: str,
        role: str,
        skills: List[str],
        client: str,
        experience_level: str,
        interview_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Extract what the client expects based on JD and question difficulty patterns.
        """
        
        # Build prompt to analyze expectations
        jd_section = f"Job Description:\n{job_description}" if job_description else "No specific job description provided."
        
        # Extract question topics and difficulty from interview
        question_topics = []
        for item in interview_history:
            q = item.get("question", "")
            q_type = item.get("type", "theoretical")
            question_topics.append(f"- {q_type.upper()}: {q[:100]}...")
        
        questions_section = "\n".join(question_topics) if question_topics else "No questions recorded."
        
        prompt = f"""Analyze what a client ({client}) expects from a candidate for this role:

**Role:** {role}
**Experience Level:** {experience_level.upper()}
**Required Skills:** {', '.join(skills)}

{jd_section}

**Interview Questions Asked:**
{questions_section}

Based on the JD and interview questions, identify:

1. **Must-Have Skills** (non-negotiable, candidate must excel at these)
2. **Nice-to-Have Skills** (good to have but not deal-breakers)
3. **Expected Knowledge Depth** for each skill (1-10 scale for {experience_level} level)
4. **Critical Focus Areas** (what the client cares about most based on question patterns)
5. **Red Flags** (what would make client reject a candidate)

Respond in JSON format:
{{
    "must_have_skills": [
        {{"skill": "name", "min_score_expected": 7, "reason": "why critical"}}
    ],
    "nice_to_have_skills": [
        {{"skill": "name", "importance": "high|medium|low"}}
    ],
    "expected_depth": {{
        "skill_name": {{"min_score": 7, "ideal_score": 9}}
    }},
    "critical_focus_areas": [
        {{"area": "name", "weight": 0.3, "description": "why important"}}
    ],
    "red_flags": [
        {{"flag": "description", "severity": "deal_breaker|major|minor"}}
    ],
    "overall_bar": "high|medium|low"
}}"""
        
        messages = [
            {
                "role": "system",
                "content": f"""You are an expert technical recruiter who understands what clients look for.
Analyze job requirements and interview patterns to identify client expectations.
Be realistic about what a {experience_level} level candidate should know."""
            },
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = await self.llm_service.generate_completion(
                messages=messages,
                temperature=0.3,
                max_tokens=1000
            )
            
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                return json.loads(json_match.group())
        except Exception as e:
            print(f"Error analyzing expectations: {e}")
        
        # Default expectations
        return {
            "must_have_skills": [{"skill": s, "min_score_expected": 6, "reason": "Listed requirement"} for s in skills[:3]],
            "nice_to_have_skills": [{"skill": s, "importance": "medium"} for s in skills[3:]],
            "expected_depth": {s: {"min_score": 6, "ideal_score": 8} for s in skills},
            "critical_focus_areas": [{"area": "Technical Knowledge", "weight": 0.4, "description": "Core requirement"}],
            "red_flags": [{"flag": "Unable to explain basic concepts", "severity": "major"}],
            "overall_bar": "medium"
        }
    
    def _calculate_performance_metrics(
        self,
        evaluations: List[Dict[str, Any]],
        interview_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate detailed performance metrics from evaluations."""
        
        if not evaluations:
            return self._empty_metrics()
        
        # Extract scores
        scores = [e.get("score", 5) for e in evaluations]
        
        # Categorize by question type
        by_type = {"theoretical": [], "practical": [], "coding": []}
        for i, item in enumerate(interview_history):
            q_type = item.get("type", "theoretical")
            if i < len(evaluations):
                by_type.get(q_type, by_type["theoretical"]).append(evaluations[i].get("score", 5))
        
        # Extract strengths and weaknesses mentioned
        all_strengths = []
        all_weaknesses = []
        for e in evaluations:
            all_strengths.extend(e.get("strengths", []))
            all_weaknesses.extend(e.get("improvements", []))
        
        # Calculate time tracking metrics
        time_metrics = self._calculate_time_metrics(interview_history, evaluations)
        
        # Calculate averages
        avg = lambda lst: sum(lst) / len(lst) if lst else 0
        
        return {
            "overall_average": avg(scores),
            "theoretical_average": avg(by_type["theoretical"]),
            "practical_average": avg(by_type["practical"]),
            "coding_average": avg(by_type["coding"]),
            "highest_score": max(scores) if scores else 0,
            "lowest_score": min(scores) if scores else 0,
            "total_questions": len(evaluations),
            "score_trend": self._calculate_trend(scores),
            "consistency": self._calculate_consistency(scores),
            "recurring_strengths": self._find_recurring_themes(all_strengths),
            "recurring_weaknesses": self._find_recurring_themes(all_weaknesses),
            "scores_by_question": scores,
            "time_management": time_metrics
        }
    
    def _calculate_time_metrics(
        self, 
        interview_history: List[Dict[str, Any]],
        evaluations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate time management metrics from interview history."""
        
        total_time_spent = 0
        total_estimated_time = 0
        questions_on_time = 0
        questions_late = 0
        questions_flagged = 0
        time_efficiency_scores = []
        
        for item in interview_history:
            time_spent = item.get("time_spent")
            estimated_time = item.get("estimated_time")
            time_status = item.get("time_status", "normal")
            
            if time_spent is not None and estimated_time is not None:
                total_time_spent += time_spent
                total_estimated_time += estimated_time
                
                # Calculate efficiency for this question (capped at 100%)
                efficiency = min(100, int((1 - (time_spent - estimated_time) / estimated_time) * 100))
                if efficiency < 0:
                    efficiency = max(0, 100 + efficiency)  # Penalty for overtime
                time_efficiency_scores.append(efficiency)
                
                if time_status == "normal":
                    questions_on_time += 1
                elif time_status == "late":
                    questions_late += 1
                elif time_status == "flagged_cheating":
                    questions_flagged += 1
        
        # Calculate overall time efficiency
        avg_efficiency = sum(time_efficiency_scores) / len(time_efficiency_scores) if time_efficiency_scores else 100
        
        # Format total time
        total_mins = total_time_spent // 60
        total_secs = total_time_spent % 60
        
        return {
            "total_time_spent": total_time_spent,
            "total_time_formatted": f"{total_mins}:{total_secs:02d}",
            "total_estimated_time": total_estimated_time,
            "questions_on_time": questions_on_time,
            "questions_late": questions_late,
            "questions_flagged": questions_flagged,
            "time_efficiency_percent": round(avg_efficiency, 1),
            "time_management_rating": self._get_time_rating(avg_efficiency, questions_late, questions_flagged)
        }
    
    def _get_time_rating(self, efficiency: float, late_count: int, flagged_count: int) -> str:
        """Get overall time management rating."""
        if flagged_count > 0:
            return "needs_review"
        if late_count > 2:
            return "poor"
        if efficiency >= 90:
            return "excellent"
        if efficiency >= 75:
            return "good"
        if efficiency >= 60:
            return "fair"
        return "poor"
    
    def _empty_metrics(self) -> Dict[str, Any]:
        return {
            "overall_average": 0,
            "theoretical_average": 0,
            "practical_average": 0,
            "coding_average": 0,
            "highest_score": 0,
            "lowest_score": 0,
            "total_questions": 0,
            "score_trend": "stable",
            "consistency": "unknown",
            "recurring_strengths": [],
            "recurring_weaknesses": [],
            "scores_by_question": [],
            "time_management": {
                "total_time_spent": 0,
                "total_time_formatted": "0:00",
                "total_estimated_time": 0,
                "questions_on_time": 0,
                "questions_late": 0,
                "questions_flagged": 0,
                "time_efficiency_percent": 0,
                "time_management_rating": "unknown"
            }
        }
    
    def _calculate_trend(self, scores: List[float]) -> str:
        """Calculate if scores improved, declined, or stayed stable."""
        if len(scores) < 3:
            return "insufficient_data"
        
        first_third = sum(scores[:len(scores)//3]) / max(1, len(scores)//3)
        last_third = sum(scores[-len(scores)//3:]) / max(1, len(scores)//3)
        
        diff = last_third - first_third
        if diff > 1:
            return "strongly_improving"
        elif diff > 0.3:
            return "improving"
        elif diff < -1:
            return "declining"
        elif diff < -0.3:
            return "slightly_declining"
        return "stable"
    
    def _calculate_consistency(self, scores: List[float]) -> str:
        if len(scores) < 2:
            return "unknown"
        
        mean = sum(scores) / len(scores)
        variance = sum((s - mean) ** 2 for s in scores) / len(scores)
        
        if variance < 0.5:
            return "very_consistent"
        elif variance < 1.5:
            return "consistent"
        elif variance < 3:
            return "moderate_variation"
        return "inconsistent"
    
    def _find_recurring_themes(self, items: List[str]) -> List[Dict[str, Any]]:
        """Find recurring themes in feedback."""
        if not items:
            return []
        
        # Simple word frequency analysis
        word_count = {}
        for item in items:
            words = item.lower().split()
            for word in words:
                if len(word) > 4:  # Skip short words
                    word_count[word] = word_count.get(word, 0) + 1
        
        # Get top themes
        sorted_themes = sorted(word_count.items(), key=lambda x: x[1], reverse=True)[:5]
        return [{"theme": theme, "frequency": count} for theme, count in sorted_themes]
    
    def _analyze_gaps(
        self,
        expectations: Dict[str, Any],
        performance: Dict[str, Any],
        interview_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze gaps between expectations and actual performance."""
        
        must_haves = expectations.get("must_have_skills", [])
        overall_avg = performance.get("overall_average", 5)
        
        gaps = []
        exceeding = []
        
        for skill_req in must_haves:
            skill = skill_req.get("skill", "Unknown")
            min_expected = skill_req.get("min_score_expected", 6)
            
            # For now, use overall average as proxy
            # In real implementation, we'd track per-skill performance
            if overall_avg < min_expected:
                gap = min_expected - overall_avg
                gaps.append({
                    "skill": skill,
                    "expected": min_expected,
                    "actual": round(overall_avg, 1),
                    "gap": round(gap, 1),
                    "severity": "critical" if gap > 2 else "moderate" if gap > 1 else "minor"
                })
            elif overall_avg > min_expected + 1:
                exceeding.append({
                    "skill": skill,
                    "expected": min_expected,
                    "actual": round(overall_avg, 1),
                    "exceeds_by": round(overall_avg - min_expected, 1)
                })
        
        # Check red flags
        red_flags_triggered = []
        for flag in expectations.get("red_flags", []):
            # Check if any evaluation mentioned inability to explain basics
            if performance.get("lowest_score", 5) < 3:
                red_flags_triggered.append({
                    "flag": flag.get("flag"),
                    "severity": flag.get("severity"),
                    "triggered_reason": f"Lowest score was {performance.get('lowest_score')}/10"
                })
        
        return {
            "skill_gaps": gaps,
            "exceeding_expectations": exceeding,
            "red_flags_triggered": red_flags_triggered,
            "gap_severity": "high" if len(gaps) > 2 else "medium" if gaps else "low",
            "meets_bar": len(gaps) == 0 and len(red_flags_triggered) == 0
        }
    
    async def _generate_enhanced_swot(
        self,
        interview_history: List[Dict[str, Any]],
        role: str,
        skills: List[str],
        client: str,
        job_description: str,
        experience_level: str,
        client_expectations: Dict[str, Any],
        performance_metrics: Dict[str, Any],
        gap_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate comprehensive SWOT with success prediction."""
        
        # Format interview history
        history_text = self._format_interview_history(interview_history)
        
        # Format expectations summary
        must_haves = ", ".join([s.get("skill", "") for s in client_expectations.get("must_have_skills", [])])
        critical_areas = ", ".join([a.get("area", "") for a in client_expectations.get("critical_focus_areas", [])])
        
        # Format gaps
        gaps_text = ""
        for gap in gap_analysis.get("skill_gaps", []):
            gaps_text += f"- {gap['skill']}: Expected {gap['expected']}/10, Got {gap['actual']}/10 (Gap: {gap['gap']})\n"
        
        exceeding_text = ""
        for exc in gap_analysis.get("exceeding_expectations", []):
            exceeding_text += f"- {exc['skill']}: Exceeds by {exc['exceeds_by']} points\n"
        
        # Get time management metrics
        time_mgmt = performance_metrics.get("time_management", {})
        time_section = f"""
**Time Management:**
- Total Time: {time_mgmt.get('total_time_formatted', 'N/A')}
- Questions On Time: {time_mgmt.get('questions_on_time', 0)}
- Questions Late: {time_mgmt.get('questions_late', 0)}
- Flagged Submissions: {time_mgmt.get('questions_flagged', 0)}
- Time Efficiency: {time_mgmt.get('time_efficiency_percent', 0)}%
- Rating: {time_mgmt.get('time_management_rating', 'unknown').upper()}"""

        prompt = f"""Create a comprehensive interview analysis for this candidate:

## CONTEXT
**Role:** {role} at {client}
**Experience Level Expected:** {experience_level.upper()}
**Required Skills:** {', '.join(skills)}

## CLIENT EXPECTATIONS (What {client} is looking for)
**Must-Have Skills:** {must_haves}
**Critical Focus Areas:** {critical_areas}
**Bar Level:** {client_expectations.get('overall_bar', 'medium').upper()}

## CANDIDATE PERFORMANCE
**Overall Score:** {performance_metrics.get('overall_average', 0):.1f}/10
**Theoretical Questions:** {performance_metrics.get('theoretical_average', 0):.1f}/10
**Practical Questions:** {performance_metrics.get('practical_average', 0):.1f}/10
**Coding Questions:** {performance_metrics.get('coding_average', 0):.1f}/10
**Score Trend:** {performance_metrics.get('score_trend', 'stable')}
**Consistency:** {performance_metrics.get('consistency', 'unknown')}
{time_section}

## GAP ANALYSIS
**Where Candidate Falls Short:**
{gaps_text if gaps_text else "No significant gaps identified"}

**Where Candidate Exceeds Expectations:**
{exceeding_text if exceeding_text else "Meeting expectations in most areas"}

**Red Flags Triggered:** {len(gap_analysis.get('red_flags_triggered', []))}

## INTERVIEW TRANSCRIPT
{history_text}

---

Based on ALL the above, provide a comprehensive analysis in this EXACT JSON format:

{{
    "client_expectations_summary": {{
        "what_client_wants": "2-3 sentence summary of what {client} is looking for",
        "bar_level_description": "Description of how high the bar is for this role"
    }},
    
    "performance_vs_expectations": {{
        "overall_verdict": "EXCEEDS|MEETS|BELOW|FAR_BELOW",
        "areas_meeting_bar": ["list of skills/areas meeting expectations"],
        "areas_below_bar": ["list of skills/areas falling short"],
        "critical_gaps": ["most important gaps that could be deal-breakers"]
    }},
    
    "strengths": [
        {{"area": "skill/quality", "description": "specific observation", "evidence": "quote/example", "client_relevance": "why this matters to {client}"}}
    ],
    
    "weaknesses": [
        {{"area": "skill/quality", "description": "specific observation", "evidence": "quote/example", "impact": "how this affects candidacy", "severity": "critical|moderate|minor"}}
    ],
    
    "opportunities": [
        {{"area": "growth area", "description": "potential for development", "timeline": "short_term|medium_term|long_term", "actionable_steps": ["step1", "step2"]}}
    ],
    
    "threats": [
        {{"concern": "description", "likelihood": "high|medium|low", "mitigation": "how to address"}}
    ],
    
    "interview_success_prediction": {{
        "probability_percentage": <number 0-100>,
        "confidence_level": "high|medium|low",
        "factors_helping": ["factor1", "factor2"],
        "factors_hurting": ["factor1", "factor2"],
        "verdict": "LIKELY_TO_CLEAR|BORDERLINE|UNLIKELY_TO_CLEAR",
        "reasoning": "2-3 sentences explaining the prediction"
    }},
    
    "improvement_roadmap": {{
        "immediate_focus": ["top 2-3 things to work on before real interview"],
        "skill_gaps_to_close": [
            {{"skill": "name", "current_level": "x/10", "target_level": "y/10", "resources": "how to improve"}}
        ],
        "practice_recommendations": ["specific practice suggestions"]
    }},
    
    "time_management_analysis": {{
        "rating": "excellent|good|fair|poor|needs_review",
        "summary": "2-3 sentence assessment of time management during interview",
        "strengths": ["positive time management observations"],
        "concerns": ["any time-related concerns, e.g., rushed answers, exceeded limits"],
        "real_interview_impact": "How this would affect a real interview"
    }},
    
    "scores": {{
        "overall": <1-100>,
        "technical_depth": <1-100>,
        "practical_application": <1-100>,
        "communication": <1-100>,
        "problem_solving": <1-100>,
        "time_management": <1-100>
    }},
    
    "recommendation": "STRONG_HIRE|HIRE|CONDITIONAL_HIRE|NEEDS_MORE_PREP|NOT_READY",
    "recommendation_summary": "2-3 sentence summary for the candidate",
    
    "final_verdict": "One sentence: Would this candidate clear a real interview at {client}?"
}}

Be honest, constructive, and base everything on evidence from the interview."""
        
        messages = [
            {
                "role": "system",
                "content": f"""You are a senior technical hiring manager at {client} who has conducted thousands of interviews.

Your analysis must be:
1. HONEST - Don't sugarcoat weaknesses
2. EVIDENCE-BASED - Reference specific answers from the interview
3. ACTIONABLE - Give specific improvement suggestions
4. REALISTIC - Consider what {experience_level} level candidates typically know

For the success prediction, consider:
- How strict {client} typically is
- Whether gaps are in must-have vs nice-to-have skills
- If the candidate showed learning ability despite gaps"""
            },
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = await self.llm_service.generate_completion(
                messages=messages,
                temperature=0.3,
                max_tokens=2500
            )
            
            swot = self._parse_swot(response)
            
            # Merge with calculated data
            return {
                "type": "enhanced_swot_analysis",
                
                # Client expectations
                "client_expectations": client_expectations,
                "client_expectations_summary": swot.get("client_expectations_summary", {}),
                
                # Performance
                "performance_metrics": performance_metrics,
                "performance_vs_expectations": swot.get("performance_vs_expectations", {}),
                
                # Gap analysis
                "gap_analysis": gap_analysis,
                
                # Traditional SWOT
                "strengths": swot.get("strengths", []),
                "weaknesses": swot.get("weaknesses", []),
                "opportunities": swot.get("opportunities", []),
                "threats": swot.get("threats", []),
                
                # Success prediction
                "interview_success_prediction": swot.get("interview_success_prediction", {
                    "probability_percentage": self._calculate_base_probability(performance_metrics, gap_analysis),
                    "confidence_level": "medium",
                    "verdict": "BORDERLINE"
                }),
                
                # Improvement roadmap
                "improvement_roadmap": swot.get("improvement_roadmap", {}),
                
                # Scores
                "scores": swot.get("scores", {
                    "overall": int(performance_metrics.get("overall_average", 5) * 10),
                    "technical_depth": int(performance_metrics.get("theoretical_average", 5) * 10),
                    "practical_application": int(performance_metrics.get("practical_average", 5) * 10),
                    "communication": 50,
                    "problem_solving": int(performance_metrics.get("coding_average", 5) * 10)
                }),
                
                # Recommendation
                "recommendation": swot.get("recommendation", "NEEDS_MORE_PREP"),
                "recommendation_summary": swot.get("recommendation_summary", ""),
                "final_verdict": swot.get("final_verdict", ""),
                
                # Metadata
                "metadata": {
                    "role": role,
                    "client": client,
                    "experience_level": experience_level,
                    "questions_asked": len(interview_history),
                    "skills_evaluated": skills
                }
            }
            
        except Exception as e:
            print(f"Error generating enhanced SWOT: {e}")
            return self._default_swot(role, performance_metrics, gap_analysis, client)
    
    def _format_interview_history(self, history: List[Dict[str, Any]]) -> str:
        """Format interview history for prompt."""
        if not history:
            return "No interview history available."
        
        text = ""
        for i, item in enumerate(history, 1):
            q = item.get("question", "N/A")
            a = item.get("answer", "N/A")
            score = item.get("score", "N/A")
            feedback = item.get("feedback", "")
            q_type = item.get("type", "unknown")
            
            text += f"""
**Q{i} ({q_type.upper()}):** {q}
**Answer:** {a[:500]}{"..." if len(a) > 500 else ""}
**Score:** {score}/10
{"**Feedback:** " + feedback if feedback else ""}
---"""
        
        return text
    
    def _calculate_base_probability(
        self,
        performance: Dict[str, Any],
        gap_analysis: Dict[str, Any]
    ) -> int:
        """Calculate base success probability from metrics."""
        
        avg = performance.get("overall_average", 5)
        
        # Start with score-based probability
        base = int(avg * 10)  # 5/10 = 50%
        
        # Adjust for gaps
        gaps = gap_analysis.get("skill_gaps", [])
        for gap in gaps:
            if gap.get("severity") == "critical":
                base -= 15
            elif gap.get("severity") == "moderate":
                base -= 8
            else:
                base -= 3
        
        # Adjust for exceeding expectations
        exceeding = gap_analysis.get("exceeding_expectations", [])
        base += len(exceeding) * 5
        
        # Adjust for red flags
        red_flags = gap_analysis.get("red_flags_triggered", [])
        for flag in red_flags:
            if flag.get("severity") == "deal_breaker":
                base -= 30
            else:
                base -= 10
        
        # Adjust for consistency
        consistency = performance.get("consistency", "moderate_variation")
        if consistency == "very_consistent":
            base += 5
        elif consistency == "inconsistent":
            base -= 5
        
        return max(5, min(95, base))  # Keep between 5-95%
    
    def _parse_swot(self, response: str) -> Dict[str, Any]:
        """Parse LLM response to extract SWOT JSON."""
        try:
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                return json.loads(json_match.group())
            return {}
        except json.JSONDecodeError:
            return {}
    
    def _default_swot(
        self,
        role: str,
        metrics: Dict[str, Any],
        gap_analysis: Dict[str, Any],
        client: str
    ) -> Dict[str, Any]:
        """Return default SWOT if analysis fails."""
        
        avg_score = metrics.get("overall_average", 5)
        probability = self._calculate_base_probability(metrics, gap_analysis)
        
        if probability >= 70:
            recommendation = "HIRE"
            verdict = "LIKELY_TO_CLEAR"
        elif probability >= 50:
            recommendation = "CONDITIONAL_HIRE"
            verdict = "BORDERLINE"
        elif probability >= 30:
            recommendation = "NEEDS_MORE_PREP"
            verdict = "BORDERLINE"
        else:
            recommendation = "NOT_READY"
            verdict = "UNLIKELY_TO_CLEAR"
        
        return {
            "type": "enhanced_swot_analysis",
            "client_expectations": {},
            "performance_metrics": metrics,
            "gap_analysis": gap_analysis,
            "strengths": [{"area": "Interview Completion", "description": "Completed the interview"}],
            "weaknesses": [{"area": "Assessment", "description": "Limited data for full analysis", "severity": "minor"}],
            "opportunities": [{"area": "Growth", "description": "Room for improvement"}],
            "threats": [],
            "interview_success_prediction": {
                "probability_percentage": probability,
                "confidence_level": "low",
                "verdict": verdict,
                "reasoning": f"Based on average score of {avg_score:.1f}/10"
            },
            "improvement_roadmap": {
                "immediate_focus": ["Review weak areas", "Practice more"],
                "skill_gaps_to_close": [],
                "practice_recommendations": []
            },
            "scores": {
                "overall": int(avg_score * 10),
                "technical_depth": int(avg_score * 10),
                "practical_application": int(avg_score * 10),
                "communication": 50,
                "problem_solving": int(avg_score * 10)
            },
            "recommendation": recommendation,
            "recommendation_summary": f"Based on interview performance of {avg_score:.1f}/10",
            "final_verdict": f"Candidate has a {probability}% chance of clearing the interview at {client}.",
            "metadata": {
                "role": role,
                "client": client,
                "questions_asked": metrics.get("total_questions", 0)
            }
        }


# Singleton instance  
swot_agent = None

def get_swot_agent(llm_service, vector_service=None):
    global swot_agent
    if swot_agent is None:
        swot_agent = SwotAgent(llm_service, vector_service)
    return swot_agent
