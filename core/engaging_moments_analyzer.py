"""
Engaging Moments Analyzer - 支持火山引擎
"""
import os
import json
import logging
from typing import List, Dict, Any, Optional
import requests

from core.config import (
    API_KEY_ENV_VARS,
    API_BASE_URLS,
    DEFAULT_MODELS,
    DEFAULT_LLM_PROVIDER
)

logger = logging.getLogger(__name__)


class EngagingMomentsAnalyzer:
    """Analyzes video content to find engaging moments"""
    
    def __init__(self, 
                 api_key: Optional[str] = None,
                 llm_provider: str = DEFAULT_LLM_PROVIDER,
                 language: str = "zh",
                 use_background: bool = False,
                 debug: bool = False,
                 custom_prompt_file: Optional[str] = None):
        """
        Initialize analyzer
        
        Args:
            api_key: API key for LLM provider
            llm_provider: LLM provider (qwen, openrouter, volcengine)
            language: Output language (zh or en)
            use_background: Whether to use background info
            debug: Enable debug mode
            custom_prompt_file: Path to custom prompt file
        """
        self.llm_provider = llm_provider.lower()
        self.language = language
        self.use_background = use_background
        self.debug = debug
        
        # Get API key
        if api_key:
            self.api_key = api_key
        else:
            env_var = API_KEY_ENV_VARS.get(self.llm_provider, "VOLCENGINE_API_KEY")
            self.api_key = os.getenv(env_var)
            
        if not self.api_key:
            raise ValueError(f"API key not found for provider: {self.llm_provider}")
        
        # Get base URL and model
        self.base_url = API_BASE_URLS.get(self.llm_provider, API_BASE_URLS["volcengine"])
        self.model = DEFAULT_MODELS.get(self.llm_provider, DEFAULT_MODELS["volcengine"])
        
        logger.info(f"Using LLM provider: {self.llm_provider}, model: {self.model}")
    
    def analyze(self, 
                transcript: str,
                video_duration: float,
                background_info: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Analyze transcript to find engaging moments
        
        Args:
            transcript: Video transcript text
            video_duration: Video duration in seconds
            background_info: Optional background information
            
        Returns:
            List of engaging moments with timestamps and descriptions
        """
        # Build prompt
        prompt = self._build_prompt(transcript, video_duration, background_info)
        
        if self.debug:
            logger.debug(f"Prompt: {prompt}")
        
        # Call LLM
        response = self._call_llm(prompt)
        
        # Parse response
        moments = self._parse_response(response)
        
        return moments
    
    def _build_prompt(self, 
                      transcript: str, 
                      video_duration: float,
                      background_info: Optional[str] = None) -> str:
        """Build analysis prompt"""
        
        if self.language == "zh":
            prompt = f"""请分析以下视频转录文本，找出最精彩的片段。

视频时长: {video_duration:.1f} 秒

转录文本:
{transcript}
"""
            if background_info:
                prompt += f"\n背景信息: {background_info}\n"
            
            prompt += """
请找出 3-5 个最精彩的片段，每个片段包含:
1. start_time: 开始时间（秒）
2. end_time: 结束时间（秒）
3. description: 片段描述
4. reason: 为什么这个片段精彩

请以 JSON 格式返回:
{
  "moments": [
    {
      "start_time": 120,
      "end_time": 150,
      "description": "精彩片段描述",
      "reason": "精彩原因"
    }
  ]
}
"""
        else:
            prompt = f"""Please analyze the following video transcript and find the most engaging moments.

Video duration: {video_duration:.1f} seconds

Transcript:
{transcript}
"""
            if background_info:
                prompt += f"\nBackground info: {background_info}\n"
            
            prompt += """
Please find 3-5 most engaging moments, each containing:
1. start_time: start time (seconds)
2. end_time: end time (seconds)
3. description: moment description
4. reason: why this moment is engaging

Return in JSON format:
{
  "moments": [
    {
      "start_time": 120,
      "end_time": 150,
      "description": "Description of the moment",
      "reason": "Why it's engaging"
    }
  ]
}
"""
        return prompt
    
    def _call_llm(self, prompt: str) -> str:
        """Call LLM API"""
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        # 火山引擎和 OpenAI 格式兼容
        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
            
        except Exception as e:
            logger.error(f"LLM API call failed: {e}")
            raise
    
    def _parse_response(self, response: str) -> List[Dict[str, Any]]:
        """Parse LLM response to extract moments"""
        try:
            # Try to find JSON in response
            # Handle cases where LLM wraps JSON in markdown code blocks
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
            else:
                json_str = response.strip()
            
            data = json.loads(json_str)
            moments = data.get("moments", [])
            
            # Validate moments
            valid_moments = []
            for moment in moments:
                if all(k in moment for k in ["start_time", "end_time", "description"]):
                    valid_moments.append(moment)
            
            return valid_moments
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.error(f"Response: {response}")
            return []
        except Exception as e:
            logger.error(f"Failed to parse response: {e}")
            return []