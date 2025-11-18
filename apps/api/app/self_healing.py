from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Selector
from app.azure_openai import azure_openai_service
from app.database import get_db_context
import json

class SelfHealingEngine:
    """Self-healing engine for Playwright selectors"""
    
    def __init__(self):
        self.selector_priority = [
            "testid",
            "role",
            "label",
            "text",
            "css",
            "xpath"
        ]
    
    def propose_locator(
        self,
        element_descriptor: Dict[str, Any],
        page_url: str
    ) -> List[Dict[str, str]]:
        """Propose multiple selector candidates for an element"""
        candidates = []
        
        if element_descriptor.get("testid"):
            candidates.append({
                "selector": f'[data-testid="{element_descriptor["testid"]}"]',
                "type": "testid",
                "confidence": 0.95,
                "playwright": f'page.getByTestId("{element_descriptor["testid"]}")'
            })
        
        if element_descriptor.get("role") and element_descriptor.get("name"):
            candidates.append({
                "selector": f'role={element_descriptor["role"]} name={element_descriptor["name"]}',
                "type": "role",
                "confidence": 0.90,
                "playwright": f'page.getByRole("{element_descriptor["role"]}", {{ name: "{element_descriptor["name"]}" }})'
            })
        
        if element_descriptor.get("label"):
            candidates.append({
                "selector": f'label={element_descriptor["label"]}',
                "type": "label",
                "confidence": 0.85,
                "playwright": f'page.getByLabel("{element_descriptor["label"]}")'
            })
        
        if element_descriptor.get("text"):
            candidates.append({
                "selector": f'text={element_descriptor["text"]}',
                "type": "text",
                "confidence": 0.75,
                "playwright": f'page.getByText("{element_descriptor["text"]}")'
            })
        
        if element_descriptor.get("id"):
            candidates.append({
                "selector": f'#{element_descriptor["id"]}',
                "type": "css",
                "confidence": 0.80,
                "playwright": f'page.locator("#{element_descriptor["id"]}")'
            })
        
        if element_descriptor.get("class"):
            candidates.append({
                "selector": f'.{element_descriptor["class"]}',
                "type": "css",
                "confidence": 0.60,
                "playwright": f'page.locator(".{element_descriptor["class"]}")'
            })
        
        return sorted(candidates, key=lambda x: x["confidence"], reverse=True)
    
    def heal_locator(
        self,
        element_key: str,
        page_url: str,
        failure_context: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Heal a failed locator using multiple strategies"""
        
        with get_db_context() as db:
            existing_selector = db.query(Selector).filter(
                Selector.element_key == element_key,
                Selector.page_url == page_url
            ).first()
            
            if existing_selector and existing_selector.candidates:
                candidates = existing_selector.candidates.get("candidates", [])
                
                for candidate in candidates:
                    if candidate.get("confidence", 0) > 0.7:
                        return {
                            "healed_selector": candidate["playwright"],
                            "type": candidate["type"],
                            "confidence": candidate["confidence"],
                            "method": "registry"
                        }
            
            embedding_query = azure_openai_service.get_embedding(
                json.dumps(failure_context.get("element_descriptor", {}))
            )
            
            similar_selectors = db.query(Selector).filter(
                Selector.page_url == page_url,
                Selector.stability_score > 0.7
            ).order_by(
                Selector.embedding.cosine_distance(embedding_query)
            ).limit(5).all()
            
            if similar_selectors:
                best_match = similar_selectors[0]
                if best_match.candidates:
                    candidates = best_match.candidates.get("candidates", [])
                    if candidates:
                        return {
                            "healed_selector": candidates[0]["playwright"],
                            "type": candidates[0]["type"],
                            "confidence": candidates[0]["confidence"] * 0.8,
                            "method": "similarity"
                        }
            
            ai_healing = azure_openai_service.heal_selector(
                element_description=json.dumps(failure_context.get("element_descriptor", {})),
                page_context=failure_context.get("page_context", {}),
                failed_selector=failure_context.get("failed_selector", "")
            )
            
            if ai_healing and ai_healing.get("recommended"):
                return {
                    "healed_selector": ai_healing["recommended"],
                    "type": "ai",
                    "confidence": 0.70,
                    "method": "ai",
                    "candidates": ai_healing.get("candidates", [])
                }
            
            return None
    
    def verify_locator(
        self,
        element_key: str,
        page_url: str,
        selector: str,
        success: bool
    ) -> None:
        """Update selector stability score based on verification"""
        
        with get_db_context() as db:
            existing_selector = db.query(Selector).filter(
                Selector.element_key == element_key,
                Selector.page_url == page_url
            ).first()
            
            if existing_selector:
                if success:
                    existing_selector.stability_score = min(
                        1.0,
                        existing_selector.stability_score + 0.1
                    )
                    from datetime import datetime
                    existing_selector.last_success_at = datetime.utcnow()
                else:
                    existing_selector.stability_score = max(
                        0.0,
                        existing_selector.stability_score - 0.2
                    )
    
    def register_selector(
        self,
        element_key: str,
        page_url: str,
        element_descriptor: Dict[str, Any],
        candidates: List[Dict[str, Any]]
    ) -> None:
        """Register a new selector in the registry"""
        
        with get_db_context() as db:
            embedding = azure_openai_service.get_embedding(
                json.dumps(element_descriptor)
            )
            
            existing = db.query(Selector).filter(
                Selector.element_key == element_key,
                Selector.page_url == page_url
            ).first()
            
            if existing:
                existing.candidates = {"candidates": candidates}
                existing.embedding = embedding
                existing.metadata = element_descriptor
            else:
                selector = Selector(
                    element_key=element_key,
                    page_url=page_url,
                    candidates={"candidates": candidates},
                    stability_score=0.5,
                    embedding=embedding,
                    metadata=element_descriptor
                )
                db.add(selector)
    
    def get_selector_stats(self, page_url: Optional[str] = None) -> Dict[str, Any]:
        """Get selector stability statistics"""
        
        with get_db_context() as db:
            query = db.query(Selector)
            
            if page_url:
                query = query.filter(Selector.page_url == page_url)
            
            total_selectors = query.count()
            stable_selectors = query.filter(Selector.stability_score > 0.8).count()
            unstable_selectors = query.filter(Selector.stability_score < 0.5).count()
            
            avg_stability = db.query(
                func.avg(Selector.stability_score)
            ).scalar() or 0.0
            
            return {
                "total_selectors": total_selectors,
                "stable_selectors": stable_selectors,
                "unstable_selectors": unstable_selectors,
                "average_stability": float(avg_stability),
                "stability_percentage": (stable_selectors / total_selectors * 100) if total_selectors > 0 else 0
            }

self_healing_engine = SelfHealingEngine()
