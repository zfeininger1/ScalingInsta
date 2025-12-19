"""
Script Factory
Generates high-quality, formatted animal fact scripts for Instagram Reels.
Supports dynamic OpenAI-powered generation.
"""

import os
import random
from typing import Dict, List, Tuple, Optional
from openai import OpenAI

# List of animal names for dynamic generation
ANIMAL_NAMES = [
    "koala", "wombat", "quokka", "capybara", "red panda", "narwhal", "beluga whale", 
    "orca", "blue whale", "giraffe", "zebra", "hippo", "cheetah", "tiger", "lion",
    "wolf", "fox", "polar bear", "panda", "raccoon", "beaver", "gorilla", "chimpanzee",
    "orangutan", "lemur", "meerkat", "cobra", "python", "komodo dragon", "frog", "turtle",
    "crocodile", "shark", "jellyfish", "eagle", "parrot", "crow", "hummingbird", "flamingo",
    "ostrich", "bat", "armadillo", "anteater", "platypus", "honey badger", "axolotl",
    "chameleon", "kangaroo", "owl", "sloth", "dolphin", "elephant", "penguin", "octopus", "otter",
    "snow leopard", "fennec fox", "manta ray", "seahorse", "peacock", "tarantula", "mantis shrimp",
]

class DynamicScriptGenerator:
    """Generates scripts using OpenAI API for infinite unique content"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not found. Set OPENAI_API_KEY environment variable or pass api_key parameter.")
        
        self.client = OpenAI(api_key=self.api_key)
        self.animal_names = ANIMAL_NAMES
    
    def get_all_animals(self) -> List[str]:
        """Return list of animal names for generation"""
        return self.animal_names.copy()
    
    def generate_script(self, animal: str) -> str:
        """
        Generate a script using OpenAI API.
        
        Args:
            animal: Name of the animal to generate a script about
            
        Returns:
            Formatted script string matching project style
        """
        prompt = f"""Generate a SHORT, conversational Instagram Reel script about {animal}. 

CRITICAL: Keep total length to 75-100 words maximum for a 30-second video.

Requirements:
1. Format: Exactly 3 SHORT paragraphs separated by blank lines
2. Paragraph 1: "Fun Fact:" + ONE specific fact (1-2 sentences max, ~25-35 words)
3. Paragraph 2: ONE additional detail or context (1-2 sentences max, ~25-35 words)
4. Paragraph 3: Brief call-to-action (1 sentence, ~15-20 words)
5. Tone: Friendly and conversational, but informative and fact-focused
6. Style: Clear, factual language. NO emojis. Concise sentences.
7. Facts should be verifiable and accurate

Example format (NO emojis):
Fun Fact: [One specific fact, 1-2 sentences].

[One additional detail, 1-2 sentences].

[Brief call-to-action]

IMPORTANT: Keep it SHORT - maximum 100 words total. Generate ONLY the script text. Do NOT include any emojis."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a creative social media content writer who specializes in fun, engaging animal facts for Instagram Reels."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.9,
                max_tokens=150  # Reduced from 300 to keep scripts shorter
            )
            
            script = response.choices[0].message.content.strip()
            return script
            
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")

if __name__ == "__main__":
    # Test generation (requires OPENAI_API_KEY env var)
    try:
        gen = DynamicScriptGenerator()
        print(f"Loaded {len(gen.get_all_animals())} animals.")
        
        # Print a sample
        sample = "koala"
        print(f"\n--- Sample Script: {sample} ---")
        print(gen.generate_script(sample))
    except Exception as e:
        print(f"Error: {e}")
