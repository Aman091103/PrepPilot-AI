"""
Text Converter Utility - Convert rich text to speech-friendly text
"""
import re
from typing import Dict


def convert_to_spoken_text(text: str) -> str:
    """
    Convert markdown/rich text to clean spoken text.
    Removes markdown formatting, simplifies code blocks, etc.
    
    Args:
        text: Original text with markdown formatting
        
    Returns:
        Clean text suitable for text-to-speech
    """
    # Remove ALL emojis and special unicode characters
    spoken = re.sub(r'[\U0001F300-\U0001F9FF]', '', text)  # Emoticons
    spoken = re.sub(r'[\U0001F600-\U0001F64F]', '', spoken)  # Emoticons
    spoken = re.sub(r'[\U0001F680-\U0001F6FF]', '', spoken)  # Transport & Map
    spoken = re.sub(r'[\U0001F1E0-\U0001F1FF]', '', spoken)  # Flags
    spoken = re.sub(r'[\U00002600-\U000027BF]', '', spoken)  # Misc symbols
    spoken = re.sub(r'[\U0001F900-\U0001F9FF]', '', spoken)  # Supplemental Symbols
    spoken = re.sub(r'[\U0001FA70-\U0001FAFF]', '', spoken)  # Symbols and Pictographs Extended-A
    spoken = re.sub(r'[👋🎉📋🌟✅👍💡❌⚠️ℹ️🔥💪📝📈🚀🤖👤🖥️]', '', spoken)  # Common emojis
    
    # Remove code blocks completely (don't speak them at all)
    spoken = re.sub(r'```[\w]*\n.*?```', ' ', spoken, flags=re.DOTALL)
    spoken = re.sub(r'`([^`]+)`', ' ', spoken)  # Remove inline code
    
    # Remove asterisks and markdown bold/italic (order matters - do *** before **)
    spoken = re.sub(r'\*\*\*(.+?)\*\*\*', r'\1', spoken)  # Bold italic
    spoken = re.sub(r'\*\*(.+?)\*\*', r'\1', spoken)  # Bold
    spoken = re.sub(r'\*(.+?)\*', r'\1', spoken)  # Italic
    spoken = re.sub(r'__(.+?)__', r'\1', spoken)  # Underline
    spoken = re.sub(r'_(.+?)_', r'\1', spoken)  # Italic underscore
    
    # Remove markdown headers (## Header -> Header)
    spoken = re.sub(r'^#{1,6}\s+', '', spoken, flags=re.MULTILINE)
    
    # Remove markdown lists - keep content only
    spoken = re.sub(r'^\s*[-*+]\s+', '', spoken, flags=re.MULTILINE)
    spoken = re.sub(r'^\s*\d+\.\s+', '', spoken, flags=re.MULTILINE)
    
    # Remove links [text](url) -> text
    spoken = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', spoken)
    
    # Remove horizontal rules (---, ___, ***)
    spoken = re.sub(r'^[-*_]{3,}$', '', spoken, flags=re.MULTILINE)
    
    # Remove blockquotes (> text -> text)
    spoken = re.sub(r'^\s*>\s+', '', spoken, flags=re.MULTILINE)
    
    # Remove tables completely
    spoken = re.sub(r'\|[^\n]+\|', '', spoken)
    
    # Remove any remaining asterisks or special markdown characters
    spoken = re.sub(r'[*_~`]', '', spoken)
    
    # Clean up multiple newlines
    spoken = re.sub(r'\n{3,}', ' ', spoken)
    spoken = re.sub(r'\n', ' ', spoken)  # Convert all newlines to spaces for voice
    
    # Clean up extra spaces
    spoken = re.sub(r' {2,}', ' ', spoken)
    
    # Remove any remaining special characters that shouldn't be spoken
    spoken = re.sub(r'[▪•◆◇○●◉]', '', spoken)
    
    # Trim
    spoken = spoken.strip()
    
    return spoken


def create_voice_friendly_message(
    full_message: str,
    question_number: int = None,
    is_coding_question: bool = False,
    is_evaluation: bool = False
) -> Dict[str, str]:
    """
    Create both display and spoken versions of a message.
    Makes voice responses brief and clear for better listening experience.
    
    Args:
        full_message: Complete message with formatting
        question_number: Current question number
        is_coding_question: Whether this is a coding question
        is_evaluation: Whether this is an evaluation response
        
    Returns:
        Dict with 'display' and 'spoken' keys
    """
    display = full_message
    
    # For coding questions, create simplified spoken version
    if is_coding_question:
        # Extract just the main question description, skip code blocks and detailed requirements
        lines = full_message.split('\n')
        spoken_lines = []
        
        in_code_block = False
        for line in lines:
            if '```' in line:
                in_code_block = not in_code_block
                continue
            
            if not in_code_block and line.strip():
                # Skip headers, task labels, requirement lists
                clean = line.strip()
                if (not clean.startswith('#') and 
                    not clean.startswith('**Task:**') and 
                    not clean.startswith('**Requirements:**') and
                    not clean.startswith('**Test Cases:**') and
                    not clean.startswith('**Example:**') and
                    not clean.startswith('-') and
                    not clean.startswith('*')):
                    spoken_lines.append(line)
        
        spoken = ' '.join(spoken_lines)
        spoken = convert_to_spoken_text(spoken)
        
        # Keep it brief - just the core question
        spoken = f"{spoken} The detailed requirements, code examples, and test cases are available in the reference panel for you."
    
    # For evaluation responses - make very brief for voice
    elif is_evaluation:
        spoken = _create_brief_evaluation(full_message)
    
    # For regular questions and messages
    else:
        # Remove markdown but keep the full question content
        spoken = convert_to_spoken_text(full_message)
        
        # If it's a long question with lots of detail, summarize
        words = spoken.split()
        if len(words) > 100:
            # Take first ~80 words as the core question
            core_question = ' '.join(words[:80])
            spoken = f"{core_question}. Additional details are in the reference panel."
        # Otherwise speak the whole thing (it's short enough)
    
    return {
        'display': display,
        'spoken': spoken
    }


def _create_brief_evaluation(full_message: str) -> str:
    """
    Create a spoken evaluation with brief feedback + mention of detailed feedback in tab + full next question.
    """
    import re
    
    # Split evaluation and next question using the separator
    parts = full_message.split('---')
    evaluation_part = parts[0] if len(parts) > 0 else full_message
    question_part = parts[1] if len(parts) > 1 else ""
    
    # Extract score
    score_match = re.search(r'Score:\s*(\d+)/(\d+)', evaluation_part)
    score_text = ""
    if score_match:
        score = score_match.group(1)
        total = score_match.group(2)
        score_num = int(score)
        
        # Brief rating
        if score_num >= 8:
            rating = "Excellent!"
        elif score_num >= 6:
            rating = "Good job."
        elif score_num >= 4:
            rating = "Okay."
        else:
            rating = "Needs work."
        
        score_text = f"{score} out of {total}. {rating}"
    
    # Try to extract main feedback (first sentence only - keep it brief for voice)
    feedback = ""
    feedback_match = re.search(r'\*\*Feedback:\*\*\s*(.+?)(?:\n\n|\*\*|$)', evaluation_part, re.DOTALL)
    if feedback_match:
        feedback_text = feedback_match.group(1).strip()
        # Get first sentence only
        sentences = re.split(r'[.!?]+', feedback_text)
        if sentences and sentences[0]:
            feedback = sentences[0].strip() + "."
    
    # Process next question if it exists
    next_question_spoken = ""
    is_coding_question = False
    
    if question_part.strip():
        # Clean up the question part
        question_clean = question_part.strip()
        
        # Check if it's a coding question
        if 'coding challenge' in question_clean.lower() or 'function' in question_clean.lower() or '```' in question_clean:
            is_coding_question = True
            
            # For coding questions, extract just the main description (first few lines only)
            lines = question_clean.split('\n')
            question_lines = []
            in_code_block = False
            line_count = 0
            
            for line in lines:
                if '```' in line:
                    in_code_block = not in_code_block
                    continue
                if not in_code_block:
                    # Keep only the main question description (not task/requirement headers)
                    clean_line = re.sub(r'\*\*.*?\*\*:?', '', line)  # Remove **Task:** etc
                    clean_line = re.sub(r'#+\s*', '', clean_line)  # Remove headers
                    clean_line = clean_line.strip()
                    if clean_line and not clean_line.startswith('-') and not clean_line.startswith('*'):
                        question_lines.append(clean_line)
                        line_count += 1
                        if line_count >= 2:  # Only first 2 lines for coding questions
                            break
            
            next_question_spoken = ' '.join(question_lines)
            next_question_spoken = convert_to_spoken_text(next_question_spoken)
        else:
            # Regular question - simplify but keep the essence
            # Remove code blocks and excessive details
            lines = question_clean.split('\n')
            question_lines = []
            in_code_block = False
            
            for line in lines:
                if '```' in line:
                    in_code_block = not in_code_block
                    continue
                if not in_code_block:
                    clean_line = re.sub(r'#+\s*', '', line)  # Remove headers
                    clean_line = clean_line.strip()
                    if clean_line and not clean_line.startswith('-') and not clean_line.startswith('*'):
                        question_lines.append(clean_line)
            
            next_question_spoken = ' '.join(question_lines)
            next_question_spoken = convert_to_spoken_text(next_question_spoken)
            
            # Limit length for regular questions too
            words = next_question_spoken.split()
            if len(words) > 50:
                next_question_spoken = ' '.join(words[:50])
    
    # Build spoken response
    spoken_parts = []
    
    # 1. Give score and brief feedback
    if score_text:
        spoken_parts.append(score_text)
    
    if feedback and len(feedback) < 200:
        spoken_parts.append(feedback)
    
    # 2. Mention detailed feedback location
    spoken_parts.append("I've added your detailed feedback in the conversation tab.")
    
    # 3. Speak the next question (simplified)
    if next_question_spoken:
        spoken_parts.append("Here's your next question.")
        spoken_parts.append(next_question_spoken)
        
        if is_coding_question:
            spoken_parts.append("The detailed requirements, code examples, and test cases are in the reference panel.")
        else:
            # For ALL questions, mention the reference panel
            spoken_parts.append("Full details are in the reference panel.")
    
    return " ".join(spoken_parts)


def extract_question_type(message: str) -> str:
    """
    Determine if message contains a coding question.
    
    Returns: 'coding', 'regular', or 'evaluation'
    """
    message_lower = message.lower()
    
    if 'coding challenge' in message_lower or '🖥️' in message:
        return 'coding'
    
    if 'score:' in message_lower or 'evaluation' in message_lower:
        return 'evaluation'
    
    return 'regular'
