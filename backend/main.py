from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from PIL import Image
import io
import os
import json
import random
import base64
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

with open("knowledge_base.json", "r", encoding="utf-8") as f:
    knowledge_base = json.load(f)

print("Knowledge base loaded successfully!")


class ImageAnalyzerAgent:
    def __init__(self):
        self.name = "Image Analyzer Agent"
    
    def analyze(self, image_data):
        img = Image.open(io.BytesIO(image_data))
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG")
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        prompt = """
        Analyze this image and describe it in 3-5 keywords or short phrases.
        Focus on:
        1. The overall mood/vibe (e.g., happy, relaxed, energetic, romantic, etc.)
        2. The main scene or setting (e.g., beach, city, nature, party, etc.)
        3. Any prominent colors or themes
        
        Return ONLY the comma-separated keywords, no extra text.
        """
        
        try:
            chat_completion = groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_base64}"}}
                        ]
                    }
                ],
                model="llama-3.2-11b-vision-preview",
                temperature=0.5,
            )
            
            keywords = chat_completion.choices[0].message.content.strip()
            return keywords
        except Exception as e:
            print(f"Error in image analysis: {e}")
            total_brightness = 150
            if total_brightness > 180:
                return "happy, bright, energetic, positive"
            elif total_brightness > 140:
                return "relaxed, calm, peaceful, sunny"
            elif total_brightness > 100:
                return "neutral, normal, everyday, casual"
            elif total_brightness > 60:
                return "emotional, moody, dramatic, evening"
            else:
                return "sad, dark, emotional, night"


class RAGRetrieverAgent:
    def __init__(self, knowledge_base):
        self.name = "RAG Retriever Agent"
        self.knowledge_base = knowledge_base
    
    def retrieve(self, query_text, n_results=20):
        query_words = set(query_text.lower().replace(",", " ").split())
        
        scored_items = []
        for item in self.knowledge_base:
            item_text = f"{item['description']} {item['category']}".lower()
            score = sum(1 for word in query_words if word in item_text)
            scored_items.append((score, item))
        
        scored_items.sort(reverse=True, key=lambda x: x[0])
        
        top_items = [item for (score, item) in scored_items[:n_results]]
        random.shuffle(top_items)
        
        return top_items


class SuggestionGeneratorAgent:
    def __init__(self):
        self.name = "Suggestion Generator Agent"
    
    def generate(self, retrieved_items):
        songs = []
        captions = []
        hashtags = []
        
        for item in retrieved_items:
            if item["type"] == "song" and len(songs) < 3:
                songs.append(f"{item['title']} - {item['artist']}")
            elif item["type"] == "caption" and len(captions) < 3:
                captions.append(item["text"])
            elif item["type"] == "hashtag" and len(hashtags) < 3:
                hashtags.append(item["text"])
        
        fallback_songs = [
            "Happy - Pharrell Williams",
            "Sunflower - Post Malone & Swae Lee",
            "Dynamite - BTS",
            "Levitating - Dua Lipa",
            "Blinding Lights - The Weeknd"
        ]
        fallback_captions = [
            "Living my best life ✨",
            "Chasing the sunset 🌅",
            "Coffee and good vibes ☕",
            "Adventure awaits 🌍",
            "Life is beautiful 🌈"
        ]
        fallback_hashtags = [
            "#HappyVibes #SunnyDay #GoodMood",
            "#NatureLover #Sunset #Peaceful",
            "#PartyTime #Fun #Energetic",
            "#Adventure #Explore #Wanderlust",
            "#SummerVibes #BeachLife #Tropical"
        ]
        
        while len(songs) < 3:
            remaining = [s for s in fallback_songs if s not in songs]
            if remaining:
                songs.append(random.choice(remaining))
        
        while len(captions) < 3:
            remaining = [c for c in fallback_captions if c not in captions]
            if remaining:
                captions.append(random.choice(remaining))
        
        while len(hashtags) < 3:
            remaining = [h for h in fallback_hashtags if h not in hashtags]
            if remaining:
                hashtags.append(random.choice(remaining))
        
        return {
            "songs": songs,
            "captions": captions,
            "hashtags": hashtags
        }


class OrchestratorAgent:
    def __init__(self, image_analyzer, rag_retriever, suggestion_generator):
        self.name = "Orchestrator Agent"
        self.image_analyzer = image_analyzer
        self.rag_retriever = rag_retriever
        self.suggestion_generator = suggestion_generator
    
    def process(self, image_data):
        print(f"{self.name} starting task...")
        
        print(f"Calling {self.image_analyzer.name}...")
        image_keywords = self.image_analyzer.analyze(image_data)
        print(f"   Image analysis: {image_keywords}")
        
        print(f"Calling {self.rag_retriever.name}...")
        retrieved_items = self.rag_retriever.retrieve(image_keywords)
        print(f"   Retrieved {len(retrieved_items)} items from knowledge base")
        
        print(f"Calling {self.suggestion_generator.name}...")
        suggestions = self.suggestion_generator.generate(retrieved_items)
        print(f"Suggestions generated successfully!")
        
        return suggestions


image_analyzer = ImageAnalyzerAgent()
rag_retriever = RAGRetrieverAgent(knowledge_base)
suggestion_generator = SuggestionGeneratorAgent()
orchestrator = OrchestratorAgent(image_analyzer, rag_retriever, suggestion_generator)


class SuggestionResponse(BaseModel):
    songs: list[str]
    captions: list[str]
    hashtags: list[str]


@app.post("/analyze-image", response_model=SuggestionResponse)
async def analyze_image(file: UploadFile = File(...)):
    image_data = await file.read()
    
    if len(image_data) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"Image is too large! Maximum size is {MAX_IMAGE_SIZE // (1024 * 1024)} MB"
        )
    
    suggestions = orchestrator.process(image_data)
    return SuggestionResponse(**suggestions)


@app.get("/")
async def root():
    return {
        "message": "AI Media Suggestions API",
        "endpoints": {
            "analyze-image": "POST /analyze-image (upload an image file to get suggestions)"
        },
        "limits": {
            "max_image_size": "10 MB"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
