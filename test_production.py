"""
GHOST IMPERIUM v1.0 - Production Test Suite
Comprehensive testing for all system components
"""

import sys
import asyncio
import json
from pathlib import Path
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def test_imports():
    """Test all critical imports"""
    print("=" * 60)
    print("🧪 TESTING IMPORTS")
    print("=" * 60)
    
    tests = [
        ("Flask", "import flask"),
        ("Flask-CORS", "import flask_cors"),
        ("Flask-SocketIO", "import flask_socketio"),
        ("CustomTkinter", "import customtkinter"),
        ("Playwright", "import playwright"),
        ("Loguru", "import loguru"),
        ("Pydantic", "import pydantic"),
        ("Cryptography", "import cryptography"),
        ("NumPy", "import numpy"),
        ("Pandas", "import pandas"),
    ]
    
    passed = 0
    failed = 0
    
    for name, import_stmt in tests:
        try:
            exec(import_stmt)
            print(f"✅ {name}")
            passed += 1
        except ImportError as e:
            print(f"❌ {name}: {e}")
            failed += 1
    
    print(f"\n📊 Results: {passed} passed, {failed} failed")
    return failed == 0

def test_bonus_system():
    """Test bonus system functionality"""
    print("\n" + "=" * 60)
    print("🎁 TESTING BONUS SYSTEM")
    print("=" * 60)
    
    try:
        from backend.bonus.optimized_bonus_system import (
            bonus_db,
            bonus_optimizer,
            session_manager,
            BonusDatabase,
            BonusOptimizer,
            BonusSessionManager
        )
        
        # Test database
        all_bonuses = bonus_db.get_all_bonuses()
        print(f"✅ Bonus database loaded: {len(all_bonuses)} bookmakers")
        
        # Test best bonuses
        best_bonuses = bonus_db.get_best_bonuses(limit=3)
        print(f"✅ Best bonuses retrieved: {len(best_bonuses)} bonuses")
        
        # Test optimizer
        plan = bonus_optimizer.calculate_optimal_plan(
            total_budget=100000,
            existing_balances={"olimp": 5000},
            risk_level="medium"
        )
        print(f"✅ Optimization plan created: {plan['total_ev']:.0f}₽ EV")
        
        # Test recommendations
        recommendations = bonus_optimizer.get_quick_recommendations(
            budget=50000,
            count=3
        )
        print(f"✅ Recommendations generated: {len(recommendations)} items")
        
        # Test session creation
        session = session_manager.create_session(
            user_id="test_user",
            bookmaker="olimp",
            deposit_amount=10000
        )
        if session:
            print(f"✅ Session created: {session.id}")
            
            # Test session report
            report = session_manager.get_session_report(session.id)
            print(f"✅ Session report generated")
        
        return True
        
    except Exception as e:
        print(f"❌ Bonus system test failed: {e}")
        return False

def test_account_manager():
    """Test account manager functionality"""
    print("\n" + "=" * 60)
    print("👥 TESTING ACCOUNT MANAGER")
    print("=" * 60)
    
    try:
        from account_manager import AccountDatabase, AuthManager, Account
        
        # Test database
        db = AccountDatabase()
        print(f"✅ Account database initialized")
        
        # Test adding account
        test_account = db.add_account(
            bookmaker="marathon",
            login="test_user",
            password="test_pass",
            proxy=None
        )
        print(f"✅ Test account added: {test_account.id}")
        
        # Test retrieving account
        retrieved = db.get_account(test_account.id)
        if retrieved:
            print(f"✅ Account retrieved successfully")
        
        # Test statistics
        stats = db.get_statistics()
        print(f"✅ Statistics generated: {stats['total']} accounts")
        
        # Test auth manager
        auth = AuthManager(db)
        engine = auth.get_engine("marathon")
        if engine:
            print(f"✅ Auth engine loaded for Marathon")
        
        # Cleanup
        db.remove_account(test_account.id)
        print(f"✅ Test account cleaned up")
        
        return True
        
    except Exception as e:
        print(f"❌ Account manager test failed: {e}")
        return False

def test_api_integration():
    """Test API integration"""
    print("\n" + "=" * 60)
    print("🔗 TESTING API INTEGRATION")
    print("=" * 60)
    
    try:
        # Test bonus API import
        from backend.bonus.bonus_api import bonus_bp, register_bonus_api
        print(f"✅ Bonus API module imported")
        
        # Test Flask app creation
        from flask import Flask
        app = Flask(__name__)
        register_bonus_api(app)
        print(f"✅ Bonus API registered with Flask")
        
        # Check routes
        rules = [rule.rule for rule in app.url_map.iter_rules()]
        bonus_routes = [r for r in rules if '/api/bonus' in r]
        print(f"✅ Bonus routes registered: {len(bonus_routes)} endpoints")
        
        return True
        
    except Exception as e:
        print(f"❌ API integration test failed: {e}")
        return False

def test_auto_betting():
    """Test auto-betting engine"""
    print("\n" + "=" * 60)
    print("🎯 TESTING AUTO-BETTING ENGINE")
    print("=" * 60)
    
    try:
        from backend.engine.auto_betting import (
            AutoBettingEngine,
            AutoBettingConfig,
            BetStatus,
            BetType,
            BetLeg,
            BetSlip
        )
        
        # Test configuration
        config = AutoBettingConfig(
            enabled=True,
            max_stake_per_bet=5000.0,
            min_profit_percent=1.0
        )
        print(f"✅ Auto-betting config created")
        
        # Test engine initialization
        engine = AutoBettingEngine(config)
        print(f"✅ Auto-betting engine initialized")
        
        # Test bet slip creation
        bet_slip = BetSlip(
            id="test_001",
            bet_type=BetType.FORK,
            legs=[
                BetLeg(
                    bookmaker="marathon",
                    event_id="evt_001",
                    sport="football",
                    league="Premier League",
                    home_team="Team A",
                    away_team="Team B",
                    market="1X2",
                    selection="1",
                    odds=2.10,
                    stake=1000.0
                )
            ],
            total_stake=1000.0,
            potential_payout=2100.0,
            profit_percent=5.0
        )
        print(f"✅ Bet slip created: {bet_slip.id}")
        
        # Test statistics
        stats = engine.get_stats()
        print(f"✅ Stats retrieved: {stats['total_bets']} bets")
        
        return True
        
    except Exception as e:
        print(f"❌ Auto-betting test failed: {e}")
        return False

def test_drivers():
    """Test bookmaker drivers"""
    print("\n" + "=" * 60)
    print("🚗 TESTING BOOKMAKER DRIVERS")
    print("=" * 60)
    
    try:
        from backend.drivers import (
            BaseDriver,
            MarathonDriver,
            PinnacleDriver,
            FonbetDriver,
            OlimpDriver
        )
        
        print(f"✅ All driver classes imported")
        
        # Test driver initialization
        marathon = MarathonDriver(headless=True)
        print(f"✅ Marathon driver initialized")
        
        pinnacle = PinnacleDriver(headless=True)
        print(f"✅ Pinnacle driver initialized")
        
        fonbet = FonbetDriver(headless=True)
        print(f"✅ Fonbet driver initialized")
        
        olimp = OlimpDriver(headless=True)
        print(f"✅ Olimp driver initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Drivers test failed: {e}")
        return False

def test_data_structures():
    """Test data structures and serialization"""
    print("\n" + "=" * 60)
    print("📊 TESTING DATA STRUCTURES")
    print("=" * 60)
    
    try:
        from backend.bonus.optimized_bonus_system import (
            BookmakerBonus,
            BonusType,
            BetType
        )
        
        # Create test bonus
        bonus = BookmakerBonus(
            bookmaker="test",
            bonus_type=BonusType.WELCOME,
            name="Test Bonus",
            bonus_percent=1.0,
            max_bonus_amount=10000,
            min_deposit=1000,
            wagering_multiplier=5.0,
            wagering_base="bonus",
            min_odds=1.5,
            allowed_bet_types=[BetType.SINGLE],
            deadline_days=30
        )
        
        print(f"✅ BookmakerBonus created: {bonus.name}")
        print(f"   - Optimal deposit: {bonus.optimal_deposit}₽")
        print(f"   - Expected value: {bonus.expected_value}₽")
        print(f"   - ROI: {bonus.roi:.1f}%")
        
        # Test serialization
        bonus_dict = {
            "bookmaker": bonus.bookmaker,
            "name": bonus.name,
            "max_bonus_amount": bonus.max_bonus_amount,
            "expected_value": bonus.expected_value
        }
        
        json_str = json.dumps(bonus_dict, ensure_ascii=False)
        print(f"✅ Serialization successful: {len(json_str)} chars")
        
        return True
        
    except Exception as e:
        print(f"❌ Data structures test failed: {e}")
        return False

def test_file_structure():
    """Test project file structure"""
    print("\n" + "=" * 60)
    print("📁 TESTING FILE STRUCTURE")
    print("=" * 60)
    
    required_files = [
        "requirements.txt",
        "setup_production.bat",
        "build_exe.py",
        "RUN_SYSTEM.bat",
        "README_PRODUCTION.md",
        ".env.example",
        "account_manager.py",
        "premium_ui.py",
        "simple_ui.py",
        "backend/__init__.py",
        "backend/api_server.py",
        "backend/bonus/__init__.py",
        "backend/bonus/optimized_bonus_system.py",
        "backend/bonus/bonus_api.py",
    ]
    
    missing = []
    existing = []
    
    for file_path in required_files:
        full_path = PROJECT_ROOT / file_path
        if full_path.exists():
            existing.append(file_path)
            print(f"✅ {file_path}")
        else:
            missing.append(file_path)
            print(f"❌ {file_path} - MISSING")
    
    print(f"\n📊 Results: {len(existing)} existing, {len(missing)} missing")
    return len(missing) == 0

def test_configuration():
    """Test configuration files"""
    print("\n" + "=" * 60)
    print("⚙️ TESTING CONFIGURATION")
    print("=" * 60)
    
    try:
        # Test requirements.txt
        req_file = PROJECT_ROOT / "requirements.txt"
        if req_file.exists():
            content = req_file.read_text()
            lines = [l.strip() for l in content.split('\n') if l.strip() and not l.startswith('#')]
            print(f"✅ requirements.txt: {len(lines)} dependencies")
        
        # Test .env.example
        env_file = PROJECT_ROOT / ".env.example"
        if env_file.exists():
            content = env_file.read_text()
            lines = [l.strip() for l in content.split('\n') if l.strip() and not l.startswith('#')]
            print(f"✅ .env.example: {len(lines)} configuration options")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("👻 GHOST IMPERIUM v1.0 - PRODUCTION TEST SUITE")
    print("=" * 60)
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    tests = [
        ("Imports", test_imports),
        ("File Structure", test_file_structure),
        ("Configuration", test_configuration),
        ("Data Structures", test_data_structures),
        ("Bonus System", test_bonus_system),
        ("Account Manager", test_account_manager),
        ("API Integration", test_api_integration),
        ("Auto-Betting Engine", test_auto_betting),
        ("Bookmaker Drivers", test_drivers),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name} test crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    failed = len(results) - passed
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\n🎯 Total: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! System is production-ready!")
        return 0
    else:
        print(f"\n⚠️ {failed} test(s) failed. Please fix issues before deployment.")
        return 1

if __name__ == "__main__":
    sys.exit(run_all_tests())