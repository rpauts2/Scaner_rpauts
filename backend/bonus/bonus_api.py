"""
Bonus System API Integration
Интеграция оптимизированной системы бонусов с API сервером
"""
from flask import Blueprint, jsonify, request
from typing import Dict, List, Optional, Any
from datetime import datetime
from loguru import logger

# Импорт оптимизированной системы бонусов
from backend.bonus.optimized_bonus_system import (
    bonus_db,
    bonus_optimizer,
    session_manager,
    BonusDatabase,
    BonusOptimizer,
    BonusSessionManager,
    WageringStatus
)

# Создание Blueprint для бонусных endpoints
bonus_bp = Blueprint('bonus', __name__, url_prefix='/api/bonus')


@bonus_bp.route('/health', methods=['GET'])
def bonus_health_check():
    """Проверка работоспособности бонусной системы"""
    return jsonify({
        'success': True,
        'status': 'online',
        'system': 'Optimized Bonus System v5.0',
        'total_bonuses': len(bonus_db.get_all_bonuses()),
        'active_sessions': len(session_manager.sessions)
    })


@bonus_bp.route('/database', methods=['GET'])
def get_bonus_database():
    """Получение полной базы данных бонусов"""
    try:
        bonuses = bonus_db.get_all_bonuses()
        
        result = []
        for bookmaker, bonus in bonuses.items():
            result.append({
                'bookmaker': bonus.bookmaker,
                'name': bonus.name,
                'bonus_type': bonus.bonus_type.value,
                'max_bonus_amount': bonus.max_bonus_amount,
                'optimal_deposit': bonus.optimal_deposit,
                'wagering_multiplier': bonus.wagering_multiplier,
                'min_odds': bonus.min_odds,
                'deadline_days': bonus.deadline_days,
                'expected_value': bonus.expected_value,
                'roi': bonus.roi,
                'difficulty': bonus.difficulty,
                'automation_score': bonus.automation_score,
                'allowed_bet_types': [bt.value for bt in bonus.allowed_bet_types]
            })
        
        return jsonify({
            'success': True,
            'bonuses': result,
            'total': len(result)
        })
    except Exception as e:
        logger.error(f"Error getting bonus database: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/best', methods=['GET'])
def get_best_bonuses():
    """Получение лучших бонусов по EV"""
    try:
        limit = request.args.get('limit', 10, type=int)
        bonuses = bonus_db.get_best_bonuses(limit=limit)
        
        result = []
        for bonus in bonuses:
            result.append({
                'bookmaker': bonus.bookmaker,
                'name': bonus.name,
                'bonus_type': bonus.bonus_type.value,
                'max_bonus_amount': bonus.max_bonus_amount,
                'optimal_deposit': bonus.optimal_deposit,
                'expected_value': bonus.expected_value,
                'roi': bonus.roi,
                'difficulty': bonus.difficulty,
                'wagering': f"{bonus.wagering_multiplier}x"
            })
        
        return jsonify({
            'success': True,
            'bonuses': result
        })
    except Exception as e:
        logger.error(f"Error getting best bonuses: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/easy', methods=['GET'])
def get_easy_bonuses():
    """Получение легких бонусов (простой отыгрыш)"""
    try:
        bonuses = bonus_db.get_easy_bonuses()
        
        result = []
        for bonus in bonuses:
            result.append({
                'bookmaker': bonus.bookmaker,
                'name': bonus.name,
                'max_bonus_amount': bonus.max_bonus_amount,
                'optimal_deposit': bonus.optimal_deposit,
                'expected_value': bonus.expected_value,
                'roi': bonus.roi,
                'wagering': f"{bonus.wagering_multiplier}x",
                'automation_score': bonus.automation_score
            })
        
        return jsonify({
            'success': True,
            'bonuses': result
        })
    except Exception as e:
        logger.error(f"Error getting easy bonuses: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/optimize', methods=['POST'])
def optimize_bonus_plan():
    """
    Расчет оптимального плана отыгрыша
    
    Body:
        {
            "budget": 100000,
            "existing_balances": {"olimp": 5000, "marathon": 0},
            "risk_level": "medium"  // low, medium, high
        }
    """
    try:
        data = request.json or {}
        
        budget = data.get('budget', 0)
        existing_balances = data.get('existing_balances', {})
        risk_level = data.get('risk_level', 'medium')
        
        if budget <= 0:
            return jsonify({
                'success': False,
                'error': 'Budget must be greater than 0'
            }), 400
        
        # Расчет оптимального плана
        plan = bonus_optimizer.calculate_optimal_plan(
            total_budget=budget,
            existing_balances=existing_balances,
            risk_level=risk_level
        )
        
        return jsonify({
            'success': True,
            'plan': plan
        })
    except Exception as e:
        logger.error(f"Error optimizing bonus plan: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/recommendations', methods=['POST'])
def get_recommendations():
    """
    Быстрые рекомендации по бонусам
    
    Body:
        {
            "budget": 50000,
            "count": 5
        }
    """
    try:
        data = request.json or {}
        
        budget = data.get('budget', 0)
        count = data.get('count', 5)
        
        if budget <= 0:
            return jsonify({
                'success': False,
                'error': 'Budget must be greater than 0'
            }), 400
        
        recommendations = bonus_optimizer.get_quick_recommendations(
            budget=budget,
            count=count
        )
        
        return jsonify({
            'success': True,
            'recommendations': recommendations
        })
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/sessions', methods=['GET'])
def get_user_sessions():
    """Получение всех сессий пользователя"""
    try:
        user_id = request.args.get('user_id')
        
        if not user_id:
            return jsonify({
                'success': False,
                'error': 'user_id is required'
            }), 400
        
        sessions = session_manager.get_user_sessions(user_id)
        
        result = []
        for session in sessions:
            result.append({
                'session_id': session.id,
                'bookmaker': session.bonus.bookmaker,
                'bonus_name': session.bonus.name,
                'status': session.status.value,
                'deposit_amount': session.deposit_amount,
                'bonus_amount': session.bonus_amount,
                'current_balance': session.current_balance,
                'wagering_progress': session.wagering_progress * 100,
                'bets_placed': session.bets_placed,
                'win_rate': session.win_rate,
                'days_remaining': session.days_remaining,
                'estimated_profit': session.estimated_profit,
                'activated_at': session.activated_at.isoformat() if session.activated_at else None
            })
        
        return jsonify({
            'success': True,
            'sessions': result
        })
    except Exception as e:
        logger.error(f"Error getting user sessions: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/sessions/create', methods=['POST'])
def create_bonus_session():
    """
    Создание новой сессии отыгрыша
    
    Body:
        {
            "user_id": "user123",
            "bookmaker": "olimp",
            "deposit_amount": 10000
        }
    """
    try:
        data = request.json or {}
        
        user_id = data.get('user_id')
        bookmaker = data.get('bookmaker')
        deposit_amount = data.get('deposit_amount', 0)
        
        if not all([user_id, bookmaker, deposit_amount]):
            return jsonify({
                'success': False,
                'error': 'user_id, bookmaker, and deposit_amount are required'
            }), 400
        
        if deposit_amount <= 0:
            return jsonify({
                'success': False,
                'error': 'deposit_amount must be greater than 0'
            }), 400
        
        # Создание сессии
        session = session_manager.create_session(
            user_id=user_id,
            bookmaker=bookmaker,
            deposit_amount=deposit_amount
        )
        
        if not session:
            return jsonify({
                'success': False,
                'error': f'Bonus for {bookmaker} not found'
            }), 404
        
        return jsonify({
            'success': True,
            'session': {
                'session_id': session.id,
                'bookmaker': session.bonus.bookmaker,
                'bonus_name': session.bonus.name,
                'status': session.status.value,
                'deposit_amount': session.deposit_amount,
                'bonus_amount': session.bonus_amount,
                'current_balance': session.current_balance,
                'required_turnover': session.required_turnover,
                'wagering_progress': session.wagering_progress * 100,
                'days_remaining': session.days_remaining,
                'expires_at': session.expires_at.isoformat() if session.expires_at else None
            }
        })
    except Exception as e:
        logger.error(f"Error creating bonus session: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/sessions/<session_id>', methods=['GET'])
def get_session_details(session_id):
    """Получение детальной информации о сессии"""
    try:
        report = session_manager.get_session_report(session_id)
        
        if 'error' in report:
            return jsonify({
                'success': False,
                'error': report['error']
            }), 404
        
        return jsonify({
            'success': True,
            'session': report
        })
    except Exception as e:
        logger.error(f"Error getting session details: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/sessions/<session_id>/balance', methods=['POST'])
def update_session_balance(session_id):
    """
    Обновление баланса сессии
    
    Body:
        {
            "balance": 15000
        }
    """
    try:
        data = request.json or {}
        balance = data.get('balance')
        
        if balance is None:
            return jsonify({
                'success': False,
                'error': 'balance is required'
            }), 400
        
        session_manager.update_session_balance(session_id, float(balance))
        
        return jsonify({
            'success': True,
            'message': 'Balance updated'
        })
    except Exception as e:
        logger.error(f"Error updating session balance: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/sessions/<session_id>/bet', methods=['POST'])
def record_session_bet(session_id):
    """
    Запись ставки в историю сессии
    
    Body:
        {
            "bet_data": {
                "bet_type": "single",
                "stake": 1000,
                "odds": 1.85,
                "potential_win": 1850
            },
            "won": true
        }
    """
    try:
        data = request.json or {}
        bet_data = data.get('bet_data', {})
        won = data.get('won', False)
        
        if not bet_data:
            return jsonify({
                'success': False,
                'error': 'bet_data is required'
            }), 400
        
        session_manager.record_bet(
            session_id=session_id,
            bet_data=bet_data,
            won=won
        )
        
        # Получение обновленного отчета
        report = session_manager.get_session_report(session_id)
        
        return jsonify({
            'success': True,
            'message': 'Bet recorded',
            'session': report
        })
    except Exception as e:
        logger.error(f"Error recording session bet: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/calculator/turnover', methods=['POST'])
def calculate_turnover():
    """
    Расчет необходимого оборота для отыгрыша
    
    Body:
        {
            "bookmaker": "olimp",
            "bonus_amount": 10000,
            "deposit_amount": 10000
        }
    """
    try:
        data = request.json or {}
        
        bookmaker = data.get('bookmaker')
        bonus_amount = data.get('bonus_amount', 0)
        deposit_amount = data.get('deposit_amount', 0)
        
        if not bookmaker:
            return jsonify({
                'success': False,
                'error': 'bookmaker is required'
            }), 400
        
        bonus = bonus_db.get_bonus(bookmaker)
        
        if not bonus:
            return jsonify({
                'success': False,
                'error': f'Bonus for {bookmaker} not found'
            }), 404
        
        # Расчет оборота
        if bonus.wagering_base == "bonus":
            required_turnover = bonus_amount * bonus.wagering_multiplier
        else:
            required_turnover = (bonus_amount + deposit_amount) * bonus.wagering_multiplier
        
        # Расчет оптимальной ставки
        from backend.bonus.optimized_bonus_system import WageringEngine
        engine = WageringEngine(bonus)
        optimal_stake = engine.calculate_optimal_stake(
            bankroll=deposit_amount + bonus_amount,
            remaining_turnover=required_turnover
        )
        
        return jsonify({
            'success': True,
            'calculation': {
                'bookmaker': bookmaker,
                'bonus_amount': bonus_amount,
                'deposit_amount': deposit_amount,
                'wagering_multiplier': bonus.wagering_multiplier,
                'wagering_base': bonus.wagering_base,
                'required_turnover': required_turnover,
                'optimal_stake': optimal_stake,
                'estimated_bets': int(required_turnover / optimal_stake) if optimal_stake > 0 else 0,
                'min_odds': bonus.min_odds,
                'allowed_bet_types': [bt.value for bt in bonus.allowed_bet_types]
            }
        })
    except Exception as e:
        logger.error(f"Error calculating turnover: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@bonus_bp.route('/statistics', methods=['GET'])
def get_bonus_statistics():
    """Получение статистики по бонусной системе"""
    try:
        all_bonuses = bonus_db.get_all_bonuses()
        
        # Статистика по базе данных
        total_bonuses = len(all_bonuses)
        easy_count = len([b for b in all_bonuses.values() if b.difficulty == "easy"])
        medium_count = len([b for b in all_bonuses.values() if b.difficulty == "medium"])
        hard_count = len([b for b in all_bonuses.values() if b.difficulty == "hard"])
        
        # Средние показатели
        avg_ev = sum(b.expected_value for b in all_bonuses.values()) / total_bonuses if total_bonuses > 0 else 0
        avg_roi = sum(b.roi for b in all_bonuses.values()) / total_bonuses if total_bonuses > 0 else 0
        avg_wagering = sum(b.wagering_multiplier for b in all_bonuses.values()) / total_bonuses if total_bonuses > 0 else 0
        
        # Статистика по сессиям
        active_sessions = len(session_manager.sessions)
        completed_sessions = len([s for s in session_manager.sessions.values() if s.status == WageringStatus.COMPLETED])
        
        return jsonify({
            'success': True,
            'statistics': {
                'database': {
                    'total_bonuses': total_bonuses,
                    'easy_bonuses': easy_count,
                    'medium_bonuses': medium_count,
                    'hard_bonuses': hard_count,
                    'average_ev': round(avg_ev, 2),
                    'average_roi': round(avg_roi, 2),
                    'average_wagering': round(avg_wagering, 2)
                },
                'sessions': {
                    'active': active_sessions,
                    'completed': completed_sessions,
                    'success_rate': (completed_sessions / active_sessions * 100) if active_sessions > 0 else 0
                }
            }
        })
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# Функция для регистрации blueprint в основном приложении
def register_bonus_api(app):
    """Регистрация бонусного API в Flask приложении"""
    app.register_blueprint(bonus_bp)
    logger.info("✅ Bonus API registered at /api/bonus")