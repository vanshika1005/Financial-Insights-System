import json
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from database import (
    save_user_memory, get_user_memory,
    get_user_profile, get_user_transactions
)

class MemoryManager:
    """Manages personalized memory for individual users."""

    def __init__(self, user_id: int):
        self.user_id = user_id

    # --- Short-Term Memory ---

    def save_short_term_memory(self, key: str, data: Any):
        """Save short-term memory (current session context)."""
        memory_data = json.dumps({
            'data': data,
            'timestamp': datetime.now().isoformat(),
            'type': 'short_term'
        })
        save_user_memory(self.user_id, 'short_term', key, memory_data)

    def get_short_term_memory(self, key: str = None) -> Optional[Dict]:
        """Retrieve short-term memory by key or all."""
        memories = get_user_memory(self.user_id, 'short_term')
        if key:
            for memory in memories:
                if memory['memory_key'] == key:
                    return json.loads(memory['memory_data'])
            return None
        return {m['memory_key']: json.loads(m['memory_data']) for m in memories}

    # --- Long-Term Memory ---

    def save_long_term_memory(self, key: str, data: Any):
        """Save long-term memory (persistent user learnings)."""
        memory_data = json.dumps({
            'data': data,
            'timestamp': datetime.now().isoformat(),
            'type': 'long_term'
        })
        save_user_memory(self.user_id, 'long_term', key, memory_data)

    def get_long_term_memory(self, key: str = None) -> Optional[Dict]:
        """Retrieve long-term memory by key or all."""
        memories = get_user_memory(self.user_id, 'long_term')
        if key:
            for memory in memories:
                if memory['memory_key'] == key:
                    return json.loads(memory['memory_data'])
            return None
        return {m['memory_key']: json.loads(m['memory_data']) for m in memories}

    # --- Conversation Context ---

    def update_conversation_context(self, context: Dict):
        """Update current conversation context."""
        self.save_short_term_memory('current_conversation', context)

    def get_conversation_context(self) -> Dict:
        """Get current conversation context."""
        context = self.get_short_term_memory('current_conversation')
        return context['data'] if context else {}

    # --- User Preferences ---

    def save_user_preferences(self, preferences: Dict):
        """Save or update user preferences."""
        existing = self.get_long_term_memory('user_preferences')
        prefs = existing['data'] if existing else {}
        prefs.update(preferences)
        self.save_long_term_memory('user_preferences', prefs)

    def get_user_preferences(self) -> Dict:
        """Get user preferences."""
        prefs = self.get_long_term_memory('user_preferences')
        return prefs['data'] if prefs else {}

    # --- Spending Patterns ---

    def save_spending_patterns(self, patterns: Dict):
        """Save identified spending patterns."""
        self.save_long_term_memory('spending_patterns', patterns)

    def get_spending_patterns(self) -> Dict:
        """Get spending patterns."""
        patterns = self.get_long_term_memory('spending_patterns')
        return patterns['data'] if patterns else {}

    # --- Financial Evolution ---

    def save_financial_evolution(self, evolution_data: Dict):
        """Track user's financial evolution over time."""
        existing = self.get_long_term_memory('financial_evolution')
        timeline = existing['data'].get('timeline', []) if existing else []
        timeline.append({
            'timestamp': datetime.now().isoformat(),
            'data': evolution_data
        })
        self.save_long_term_memory('financial_evolution', {'timeline': timeline})

    def get_financial_evolution(self) -> Dict:
        """Retrieve user's financial evolution timeline."""
        evolution = self.get_long_term_memory('financial_evolution')
        return evolution['data'] if evolution else {'timeline': []}

    # --- Personalized Context for AI Agents ---

    def get_personalized_context(self) -> Dict:
        """Aggregate all relevant user context for agentic AI."""
        profile = get_user_profile(self.user_id)
        recent_transactions = get_user_transactions(self.user_id, limit=50)
        return {
            'user_profile': profile,
            'recent_transactions': recent_transactions,
            'conversation_context': self.get_conversation_context(),
            'user_preferences': self.get_user_preferences(),
            'spending_patterns': self.get_spending_patterns(),
            'financial_evolution': self.get_financial_evolution(),
            'timestamp': datetime.now().isoformat()
        }

    # --- Memory Maintenance ---

    def clean_old_short_term_memory(self, days: int = 1):
        """Mark short-term memories older than `days` as cleaned."""
        cutoff = datetime.now() - timedelta(days=days)
        memories = get_user_memory(self.user_id, 'short_term')
        for memory in memories:
            memory_data = json.loads(memory['memory_data'])
            memory_timestamp = datetime.fromisoformat(memory_data['timestamp'])
            if memory_timestamp < cutoff:
                self.save_short_term_memory(f"cleaned_{memory['memory_key']}", {
                    'cleaned_at': datetime.now().isoformat(),
                    'original_timestamp': memory_data['timestamp']
                })

    # --- Behavior Change Analysis ---

    def analyze_user_behavior_changes(self) -> Dict:
        """Analyze changes in user behavior over time."""
        evolution = self.get_financial_evolution()
        timeline = evolution.get('timeline', [])
        if len(timeline) < 2:
            return {'status': 'insufficient_data'}

        recent_data = timeline[-1]['data']
        older_data = timeline[-2]['data']

        changes = {
            'spending_trend': 'stable',
            'category_shifts': [],
            'behavior_changes': [],
            'analysis_timestamp': datetime.now().isoformat()
        }

        # Analyze spending trend
        if 'total_spent' in recent_data and 'total_spent' in older_data:
            if recent_data['total_spent'] > older_data['total_spent'] * 1.1:
                changes['spending_trend'] = 'increasing'
            elif recent_data['total_spent'] < older_data['total_spent'] * 0.9:
                changes['spending_trend'] = 'decreasing'

        # Example: Detect category shifts
        if 'categories' in recent_data and 'categories' in older_data:
            old_cats = set(older_data['categories'].keys())
            new_cats = set(recent_data['categories'].keys())
            added = new_cats - old_cats
            removed = old_cats - new_cats
            if added:
                changes['category_shifts'].append({'added_categories': list(added)})
            if removed:
                changes['category_shifts'].append({'removed_categories': list(removed)})

        # Example: Detect notable behavior changes (expand as needed)
        # e.g., large single transactions, new recurring expenses, etc.

        return changes
