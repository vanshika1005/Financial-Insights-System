import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
from database import get_user_transactions, get_user_profile
from memory_manager import MemoryManager

class TransactionAnalyzer:
    """Analyzes individual user's transaction patterns for personalized insights"""
    
    def __init__(self, user_id: int):
        self.user_id = user_id
        self.memory_manager = MemoryManager(user_id)
    
    def analyze_spending_patterns(self) -> Dict[str, Any]:
        """Comprehensive analysis of user's spending patterns"""
        transactions = get_user_transactions(self.user_id, limit=200)
        profile = get_user_profile(self.user_id)
        
        if not transactions:
            return {'status': 'no_transactions', 'message': 'No transaction data available for analysis'}
        
        df = pd.DataFrame(transactions)
        
        analysis = {
            'overview': self._get_spending_overview(df),
            'category_analysis': self._analyze_categories(df),
            'temporal_patterns': self._analyze_temporal_patterns(df),
            'behavioral_insights': self._analyze_behavior(df, profile),
            'trend_analysis': self._analyze_trends(df),
            'anomaly_detection': self._detect_anomalies(df),
            'efficiency_metrics': self._calculate_efficiency_metrics(df),
            'personalized_observations': self._generate_personalized_observations(df, profile)
        }
        
        # Save analysis to memory
        self.memory_manager.save_spending_patterns(analysis)
        
        return analysis
    
    def _get_spending_overview(self, df: pd.DataFrame) -> Dict:
        """Get high-level spending overview"""
        df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        df['date'] = pd.to_datetime(df['date'])
        
        expenses = df[df['transaction_type'] == 'expense']
        income = df[df['transaction_type'] == 'income']
        
        return {
            'total_transactions': len(df),
            'total_expenses': float(expenses['amount'].sum()) if not expenses.empty else 0,
            'total_income': float(income['amount'].sum()) if not income.empty else 0,
            'avg_transaction_amount': float(df['amount'].mean()) if not df.empty else 0,
            'date_range': {
                'start': df['date'].min().isoformat() if not df.empty else None,
                'end': df['date'].max().isoformat() if not df.empty else None,
                'days_covered': (df['date'].max() - df['date'].min()).days if not df.empty else 0
            },
            'net_flow': float(income['amount'].sum() - expenses['amount'].sum()) if not income.empty and not expenses.empty else 0
        }
    
    def _analyze_categories(self, df: pd.DataFrame) -> Dict:
        """Deep analysis of spending by category"""
        expenses = df[df['transaction_type'] == 'expense']
        
        if expenses.empty:
            return {'status': 'no_expense_data'}
        
        expenses['amount'] = pd.to_numeric(expenses['amount'], errors='coerce')
        
        category_stats = {}
        total_spending = expenses['amount'].sum()
        
        for category in expenses['category'].unique():
            cat_data = expenses[expenses['category'] == category]
            
            category_stats[category] = {
                'total_amount': float(cat_data['amount'].sum()),
                'percentage_of_total': float(cat_data['amount'].sum() / total_spending * 100) if total_spending > 0 else 0,
                'transaction_count': len(cat_data),
                'avg_amount': float(cat_data['amount'].mean()),
                'frequency': len(cat_data) / len(expenses) * 100,
                'amount_range': {
                    'min': float(cat_data['amount'].min()),
                    'max': float(cat_data['amount'].max()),
                    'std': float(cat_data['amount'].std())
                }
            }
        
        # Identify top categories
        sorted_categories = sorted(category_stats.items(), 
                                 key=lambda x: x[1]['total_amount'], 
                                 reverse=True)
        
        return {
            'category_breakdown': category_stats,
            'top_categories': sorted_categories[:5],
            'most_frequent_category': max(category_stats.items(), 
                                        key=lambda x: x[1]['transaction_count'])[0] if category_stats else None,
            'highest_avg_category': max(category_stats.items(), 
                                      key=lambda x: x[1]['avg_amount'])[0] if category_stats else None
        }
    
    def _analyze_temporal_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze spending patterns over time"""
        df['date'] = pd.to_datetime(df['date'])
        df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        
        expenses = df[df['transaction_type'] == 'expense']
        
        if expenses.empty:
            return {'status': 'no_expense_data'}
        
        # Add time-based columns
        expenses = expenses.copy()
        expenses['day_of_week'] = expenses['date'].dt.day_name()
        expenses['hour'] = expenses['date'].dt.hour
        expenses['month'] = expenses['date'].dt.month
        expenses['week'] = expenses['date'].dt.isocalendar().week
        
        patterns = {
            'daily_patterns': expenses.groupby('day_of_week')['amount'].agg(['sum', 'mean', 'count']).to_dict(),
            'hourly_patterns': expenses.groupby('hour')['amount'].agg(['sum', 'mean', 'count']).to_dict(),
            'monthly_patterns': expenses.groupby('month')['amount'].agg(['sum', 'mean', 'count']).to_dict(),
            'weekly_trends': expenses.groupby('week')['amount'].sum().to_dict()
        }
        
        # Identify peak times
        daily_spending = expenses.groupby('day_of_week')['amount'].sum()
        hourly_spending = expenses.groupby('hour')['amount'].sum()
        
        patterns['insights'] = {
            'peak_spending_day': daily_spending.idxmax() if not daily_spending.empty else None,
            'peak_spending_hour': int(hourly_spending.idxmax()) if not hourly_spending.empty else None,
            'weekend_vs_weekday': self._compare_weekend_weekday_spending(expenses),
            'spending_consistency': self._calculate_spending_consistency(expenses)
        }
        
        return patterns
    
    def _compare_weekend_weekday_spending(self, expenses: pd.DataFrame) -> Dict:
        """Compare weekend vs weekday spending"""
        expenses['is_weekend'] = expenses['date'].dt.dayofweek >= 5
        
        weekend_spending = expenses[expenses['is_weekend']]['amount'].sum()
        weekday_spending = expenses[~expenses['is_weekend']]['amount'].sum()
        
        weekend_days = expenses[expenses['is_weekend']]['date'].dt.date.nunique()
        weekday_days = expenses[~expenses['is_weekend']]['date'].dt.date.nunique()
        
        return {
            'weekend_total': float(weekend_spending),
            'weekday_total': float(weekday_spending),
            'weekend_avg_per_day': float(weekend_spending / weekend_days) if weekend_days > 0 else 0,
            'weekday_avg_per_day': float(weekday_spending / weekday_days) if weekday_days > 0 else 0,
            'weekend_preference': weekend_spending > weekday_spending
        }
    
    def _calculate_spending_consistency(self, expenses: pd.DataFrame) -> Dict:
        """Calculate spending consistency metrics"""
        daily_spending = expenses.groupby(expenses['date'].dt.date)['amount'].sum()
        
        return {
            'coefficient_of_variation': float(daily_spending.std() / daily_spending.mean()) if daily_spending.mean() > 0 else 0,
            'spending_volatility': 'high' if daily_spending.std() > daily_spending.mean() else 'moderate' if daily_spending.std() > daily_spending.mean() * 0.5 else 'low'
        }
    
    def _analyze_behavior(self, df: pd.DataFrame, profile: Dict) -> Dict:
        """Analyze financial behavior patterns"""
        expenses = df[df['transaction_type'] == 'expense']
        income = df[df['transaction_type'] == 'income']
        
        if expenses.empty:
            return {'status': 'no_expense_data'}
        
        expenses['amount'] = pd.to_numeric(expenses['amount'], errors='coerce')
        
        behavior = {
            'spending_impulse': self._analyze_spending_impulse(expenses),
            'budget_adherence': self._analyze_budget_adherence(expenses, profile),
            'financial_discipline': self._assess_financial_discipline(expenses, income),
            'goal_alignment': self._assess_goal_alignment(expenses, profile),
            'risk_indicators': self._identify_risk_indicators(expenses, income, profile)
        }
        
        return behavior
    
    def _analyze_spending_impulse(self, expenses: pd.DataFrame) -> Dict:
        """Analyze impulsive spending patterns"""
        # Look for patterns that might indicate impulse spending
        high_amount_threshold = expenses['amount'].quantile(0.9)
        high_amount_transactions = expenses[expenses['amount'] > high_amount_threshold]
        
        # Categories that might indicate impulse spending
        impulse_categories = ['Shopping', 'Entertainment', 'Travel']
        impulse_spending = expenses[expenses['category'].isin(impulse_categories)]
        
        return {
            'high_amount_frequency': len(high_amount_transactions) / len(expenses) * 100,
            'impulse_category_percentage': impulse_spending['amount'].sum() / expenses['amount'].sum() * 100,
            'avg_impulse_amount': float(impulse_spending['amount'].mean()) if not impulse_spending.empty else 0,
            'impulse_score': self._calculate_impulse_score(expenses)
        }
    
    def _calculate_impulse_score(self, expenses: pd.DataFrame) -> float:
        """Calculate an impulse spending score (0-100)"""
        # Simple scoring based on spending variability and category distribution
        amount_cv = expenses['amount'].std() / expenses['amount'].mean() if expenses['amount'].mean() > 0 else 0
        
        impulse_categories = ['Shopping', 'Entertainment']
        impulse_ratio = len(expenses[expenses['category'].isin(impulse_categories)]) / len(expenses)
        
        # Combine metrics (simple approach)
        impulse_score = min(100, (amount_cv * 50) + (impulse_ratio * 50))
        
        return float(impulse_score)
    
    def _analyze_budget_adherence(self, expenses: pd.DataFrame, profile: Dict) -> Dict:
        """Analyze how well user adheres to their expected budget"""
        if not profile:
            return {'status': 'no_profile_data'}
        
        monthly_expenses_range = profile.get('monthly_expenses', '')
        actual_monthly_spending = expenses['amount'].sum()
        
        # Map ranges to approximate values
        range_mapping = {
            '<20K': (0, 20000),
            '20K–40K': (20000, 40000),
            '40K–70K': (40000, 70000),
            '>70K': (70000, float('inf'))
        }
        
        expected_range = range_mapping.get(monthly_expenses_range, (0, 50000))
        
        return {
            'expected_range': monthly_expenses_range,
            'expected_min': expected_range[0],
            'expected_max': expected_range[1] if expected_range[1] != float('inf') else 100000,
            'actual_spending': float(actual_monthly_spending),
            'within_budget': expected_range[0] <= actual_monthly_spending <= expected_range[1],
            'variance_percentage': ((actual_monthly_spending - expected_range[1]) / expected_range[1] * 100) if expected_range[1] != float('inf') else 0
        }
    
    def _assess_financial_discipline(self, expenses: pd.DataFrame, income: pd.DataFrame) -> Dict:
        """Assess financial discipline based on spending patterns"""
        total_expenses = expenses['amount'].sum()
        total_income = income['amount'].sum() if not income.empty else 0
        
        spending_ratio = total_expenses / total_income if total_income > 0 else float('inf')
        
        # Analyze spending consistency
        daily_spending = expenses.groupby(expenses['date'].dt.date)['amount'].sum()
        spending_cv = daily_spending.std() / daily_spending.mean() if daily_spending.mean() > 0 else 0
        
        return {
            'spending_ratio': float(spending_ratio),
            'discipline_score': self._calculate_discipline_score(spending_ratio, spending_cv),
            'consistency_rating': 'high' if spending_cv < 0.5 else 'moderate' if spending_cv < 1.0 else 'low'
        }
    
    def _calculate_discipline_score(self, spending_ratio: float, spending_cv: float) -> float:
        """Calculate financial discipline score (0-100)"""
        # Higher score for lower spending ratio and more consistent spending
        ratio_score = max(0, 100 - (spending_ratio * 100))
        consistency_score = max(0, 100 - (spending_cv * 50))
        
        return (ratio_score + consistency_score) / 2
    
    def _assess_goal_alignment(self, expenses: pd.DataFrame, profile: Dict) -> Dict:
        """Assess how spending aligns with financial goals"""
        if not profile:
            return {'status': 'no_profile_data'}
        
        financial_goal = profile.get('financial_goals', '')
        
        # Analyze spending categories relevant to goals
        goal_relevant_spending = self._calculate_goal_relevant_spending(expenses, financial_goal)
        
        return {
            'stated_goal': financial_goal,
            'goal_relevant_spending': goal_relevant_spending,
            'alignment_score': self._calculate_goal_alignment_score(expenses, financial_goal)
        }
    
    def _calculate_goal_relevant_spending(self, expenses: pd.DataFrame, goal: str) -> Dict:
        """Calculate spending relevant to financial goals"""
        total_spending = expenses['amount'].sum()
        
        if goal == 'Investment':
            investment_spending = expenses[expenses['category'] == 'Investment']['amount'].sum()
            return {'investment_spending': float(investment_spending), 'percentage': float(investment_spending / total_spending * 100) if total_spending > 0 else 0}
        elif goal == 'Savings':
            discretionary_categories = ['Entertainment', 'Shopping', 'Travel']
            discretionary_spending = expenses[expenses['category'].isin(discretionary_categories)]['amount'].sum()
            return {'discretionary_spending': float(discretionary_spending), 'percentage': float(discretionary_spending / total_spending * 100) if total_spending > 0 else 0}
        elif goal == 'Debt clearance':
            essential_categories = ['Food & Dining', 'Bills & Utilities', 'Healthcare', 'Transportation']
            essential_spending = expenses[expenses['category'].isin(essential_categories)]['amount'].sum()
            return {'essential_spending': float(essential_spending), 'percentage': float(essential_spending / total_spending * 100) if total_spending > 0 else 0}
        else:
            return {'status': 'goal_not_recognized'}
    
    def _calculate_goal_alignment_score(self, expenses: pd.DataFrame, goal: str) -> float:
        """Calculate goal alignment score (0-100)"""
        # Simplified scoring based on goal type
        if goal == 'Savings':
            discretionary_categories = ['Entertainment', 'Shopping', 'Travel']
            discretionary_ratio = expenses[expenses['category'].isin(discretionary_categories)]['amount'].sum() / expenses['amount'].sum()
            return max(0, 100 - (discretionary_ratio * 100))
        elif goal == 'Investment':
            investment_ratio = expenses[expenses['category'] == 'Investment']['amount'].sum() / expenses['amount'].sum()
            return min(100, investment_ratio * 200)  # Boost score for investment spending
        else:
            return 50.0  # Neutral score for other goals
    
    def _identify_risk_indicators(self, expenses: pd.DataFrame, income: pd.DataFrame, profile: Dict) -> List[Dict]:
        """Identify financial risk indicators"""
        risks = []
        
        total_expenses = expenses['amount'].sum()
        total_income = income['amount'].sum() if not income.empty else 0
        
        # High spending ratio
        if total_income > 0 and total_expenses / total_income > 0.9:
            risks.append({
                'type': 'high_spending_ratio',
                'severity': 'high',
                'description': f'Spending {total_expenses/total_income*100:.1f}% of income',
                'recommendation': 'Consider reducing discretionary expenses'
            })
        
        # Inconsistent spending
        daily_spending = expenses.groupby(expenses['date'].dt.date)['amount'].sum()
        if not daily_spending.empty and daily_spending.std() > daily_spending.mean():
            risks.append({
                'type': 'inconsistent_spending',
                'severity': 'medium',
                'description': 'High variability in daily spending patterns',
                'recommendation': 'Create a consistent spending plan'
            })
        
        return risks
    
    def _analyze_trends(self, df: pd.DataFrame) -> Dict:
        """Analyze spending trends over time"""
        expenses = df[df['transaction_type'] == 'expense']
        
        if expenses.empty or len(expenses) < 10:
            return {'status': 'insufficient_data'}
        
        expenses['date'] = pd.to_datetime(expenses['date'])
        expenses['amount'] = pd.to_numeric(expenses['amount'], errors='coerce')
        
        # Weekly trends
        expenses['week'] = expenses['date'].dt.isocalendar().week
        weekly_spending = expenses.groupby('week')['amount'].sum()
        
        # Calculate trend
        if len(weekly_spending) >= 3:
            recent_avg = weekly_spending.tail(2).mean()
            earlier_avg = weekly_spending.head(2).mean()
            trend_direction = 'increasing' if recent_avg > earlier_avg * 1.1 else 'decreasing' if recent_avg < earlier_avg * 0.9 else 'stable'
        else:
            trend_direction = 'insufficient_data'
        
        return {
            'trend_direction': trend_direction,
            'weekly_spending': weekly_spending.to_dict(),
            'trend_analysis': {
                'recent_average': float(recent_avg) if 'recent_avg' in locals() else 0,
                'earlier_average': float(earlier_avg) if 'earlier_avg' in locals() else 0
            }
        }
    
    def _detect_anomalies(self, df: pd.DataFrame) -> Dict:
        """Detect anomalous transactions"""
        expenses = df[df['transaction_type'] == 'expense']
        
        if expenses.empty:
            return {'status': 'no_expense_data'}
        
        expenses['amount'] = pd.to_numeric(expenses['amount'], errors='coerce')
        
        # Statistical anomaly detection
        Q1 = expenses['amount'].quantile(0.25)
        Q3 = expenses['amount'].quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        anomalies = expenses[(expenses['amount'] < lower_bound) | (expenses['amount'] > upper_bound)]
        
        return {
            'anomaly_count': len(anomalies),
            'anomaly_percentage': len(anomalies) / len(expenses) * 100,
            'high_value_anomalies': anomalies[anomalies['amount'] > upper_bound].to_dict('records'),
            'low_value_anomalies': anomalies[anomalies['amount'] < lower_bound].to_dict('records'),
            'thresholds': {
                'lower_bound': float(lower_bound),
                'upper_bound': float(upper_bound)
            }
        }
    
    def _calculate_efficiency_metrics(self, df: pd.DataFrame) -> Dict:
        """Calculate transaction efficiency metrics"""
        expenses = df[df['transaction_type'] == 'expense']
        
        if expenses.empty:
            return {'status': 'no_expense_data'}
        
        expenses['amount'] = pd.to_numeric(expenses['amount'], errors='coerce')
        
        # Calculate various efficiency metrics
        total_transactions = len(expenses)
        total_amount = expenses['amount'].sum()
        avg_transaction_size = total_amount / total_transactions if total_transactions > 0 else 0
        
        # Category efficiency
        category_efficiency = {}
        for category in expenses['category'].unique():
            cat_data = expenses[expenses['category'] == category]
            category_efficiency[category] = {
                'transactions_per_amount': len(cat_data) / cat_data['amount'].sum() if cat_data['amount'].sum() > 0 else 0,
                'avg_transaction_size': float(cat_data['amount'].mean())
            }
        
        return {
            'avg_transaction_size': float(avg_transaction_size),
            'transaction_frequency': total_transactions,
            'category_efficiency': category_efficiency,
            'efficiency_score': self._calculate_overall_efficiency_score(expenses)
        }
    
    def _calculate_overall_efficiency_score(self, expenses: pd.DataFrame) -> float:
        """Calculate overall efficiency score"""
        # Simple scoring based on transaction patterns
        # Lower score for many small transactions, higher for fewer larger transactions
        
        total_amount = expenses['amount'].sum()
        transaction_count = len(expenses)
        
        if transaction_count == 0 or total_amount == 0:
            return 0
        
        avg_transaction = total_amount / transaction_count
        efficiency_score = min(100, avg_transaction / 100)  # Simplified calculation
        
        return float(efficiency_score)
    
    def _generate_personalized_observations(self, df: pd.DataFrame, profile: Dict) -> List[str]:
        """Generate personalized observations about user's spending"""
        observations = []
        
        expenses = df[df['transaction_type'] == 'expense']
        
        if expenses.empty:
            return ["No expense data available for analysis"]
        
        expenses['amount'] = pd.to_numeric(expenses['amount'], errors='coerce')
        
        # Top spending category
        top_category = expenses.groupby('category')['amount'].sum().idxmax()
        top_category_amount = expenses.groupby('category')['amount'].sum().max()
        total_spending = expenses['amount'].sum()
        
        observations.append(f"Your highest spending category is {top_category}, accounting for {top_category_amount/total_spending*100:.1f}% of total expenses")
        
        # Spending consistency
        daily_spending = expenses.groupby(expenses['date'].dt.date)['amount'].sum()
        cv = daily_spending.std() / daily_spending.mean() if daily_spending.mean() > 0 else 0
        
        if cv < 0.5:
            observations.append("You maintain very consistent daily spending patterns")
        elif cv > 1.0:
            observations.append("Your daily spending shows high variability - consider creating a more structured budget")
        
        # Weekend vs weekday spending
        expenses['is_weekend'] = pd.to_datetime(expenses['date']).dt.dayofweek >= 5
        weekend_spending = expenses[expenses['is_weekend']]['amount'].sum()
        weekday_spending = expenses[~expenses['is_weekend']]['amount'].sum()
        
        if weekend_spending > weekday_spending:
            observations.append("You tend to spend more on weekends than weekdays")
        
        return observations
