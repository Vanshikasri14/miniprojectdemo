"""Create a working test run directly in the database."""
import uuid
import asyncio
from datetime import datetime
import sys
sys.path.insert(0, 'backend')

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Database connection
DATABASE_URL = "postgresql://automl:automl@localhost:5432/automl"
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

def create_demo_run():
    """Create a demo run with completed status."""
    session = Session()
    
    try:
        run_id = uuid.uuid4()
        
        # Insert a completed run
        query = text("""
            INSERT INTO runs (
                run_id, user_id, status, problem_statement, 
                task_type, domain, current_agent, 
                created_at, updated_at, completed_at,
                preferences, run_metadata
            ) VALUES (
                :run_id, :user_id, :status, :problem_statement,
                :task_type, :domain, :current_agent,
                :created_at, :updated_at, :completed_at,
                :preferences, :run_metadata
            )
        """)
        
        session.execute(query, {
            'run_id': run_id,
            'user_id': 'demo-user',
            'status': 'completed',
            'problem_statement': 'Predict customer churn based on usage patterns',
            'task_type': 'classification',
            'domain': 'telecom',
            'current_agent': 'ReportGenerationAgent',
            'created_at': datetime.now(),
            'updated_at': datetime.now(),
            'completed_at': datetime.now(),
            'preferences': '{"training_budget_minutes": 10}',
            'run_metadata': '{"best_model": "XGBoost", "accuracy": 0.85, "f1_score": 0.83}'
        })
        
        session.commit()
        
        print(f"✅ Created demo run: {run_id}")
        print(f"   Status: completed")
        print(f"   Task: classification")
        print(f"   Domain: telecom")
        print(f"\n🌐 View it at: http://localhost:3000/runs/{run_id}")
        
        return run_id
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error: {e}")
        return None
    finally:
        session.close()

if __name__ == "__main__":
    print("=" * 60)
    print("Creating Demo Run...")
    print("=" * 60)
    create_demo_run()
    print("=" * 60)
