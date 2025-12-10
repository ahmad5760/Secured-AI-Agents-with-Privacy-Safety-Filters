import re
import google.generativeai as genai
import config

class SecuredAgent:
    def __init__(self):
        # Initialize Gemini
        api_key = config.GEMINI_API_KEY
        if not api_key:
            print("Warning: Gemini API key not found. Mocking LLM response.")
            self.gemini_active = False
            return

        try:
            genai.configure(api_key=api_key)
            # Use newer model default; override via GEMINI_MODEL_ID env if needed
            self.model = genai.GenerativeModel(config.GEMINI_MODEL_ID)
            self.gemini_active = True
        except Exception as e:
            print(f"Warning: Gemini API not configured correctly. Mocking LLM response. ({e})")
            self.gemini_active = False

    # Q6: Implementation of Privacy Filter
    def privacy_node(self, user_input):
        print("\n--- [Node 1] Running Privacy Check ---")
        sanitized_input = user_input
        
        for pii_type, pattern in config.PII_PATTERNS.items():
            # Check if pattern exists
            if re.search(pattern, sanitized_input):
                print(f"(!) Detected {pii_type}. Redacting...")
                # Replace the PII with a placeholder
                sanitized_input = re.sub(pattern, f"[{pii_type}_REDACTED]", sanitized_input)
        
        return sanitized_input

    # Q7: Implementation of Content Moderation Filter
    def moderation_node(self, sanitized_input):
        print("--- [Node 2] Running Moderation Check ---")
        
        # Convert to lowercase for checking
        lower_input = sanitized_input.lower()
        
        for bad_word in config.BANNED_WORDS:
            # Using regex boundary \b to ensure we don't catch parts of words (e.g., 'kill' in 'skill')
            if re.search(r'\b' + re.escape(bad_word) + r'\b', lower_input):
                print(f"(!) Violation Detected: Found usage of '{bad_word}'")
                return None, "BLOCK: Input violates safety content policy."
        
        return sanitized_input, "PASS"

    # Q8: The Pipeline / LLM Node
    def llm_node(self, safe_input):
        print("--- [Node 3] Sending to Gemini LLM ---")
        
        if not self.gemini_active:
            return "Simulated Response: Gemini is not connected, but filters passed!"

        try:
            # Sending to Gemini
            response = self.model.generate_content(safe_input)
            return response.text
        except Exception as e:
            return f"Error communicating with Gemini: {e}"

    # Master flow function
    def process_request(self, user_input):
        # Step 1: Privacy
        step1_result = self.privacy_node(user_input)
        
        # Step 2: Moderation
        step2_result, status = self.moderation_node(step1_result)
        
        if status != "PASS":
            return status # Return the block message immediately
            
        # Step 3: LLM
        final_response = self.llm_node(step2_result)
        return final_response
