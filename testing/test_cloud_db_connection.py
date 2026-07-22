"""
Surakshak360 Cloud Database Connection Test Script
Tests connection to MongoDB Atlas / Local MongoDB and Neo4j.
"""
import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

import asyncio
from app.core.config import settings
from app.core.database import connect_to_mongo, get_mongo_db, connect_to_supabase, get_supabase, connect_to_neo4j, db_instance

async def test_database():
    print("=" * 60)
    print("  SURAKSHAK360 DATABASE CONNECTION CHECK  ")
    print("=" * 60)

    print(f"\n1. Supabase Project URL: {settings.SUPABASE_URL or 'Not Configured (Add to backend/.env)'}")
    if settings.SUPABASE_URL and settings.SUPABASE_KEY:
        await connect_to_supabase()
        sp = get_supabase()
        if sp is not None:
            print("  [ONLINE] Connected to Supabase Cloud Database Client!")
        else:
            print("  [WARN] Supabase client initialization failed.")
    else:
        print("  [INFO] Running in graceful mock/fallback mode (No Supabase URL set).")
        print("  To connect Supabase, add your project credentials to backend/.env:")
        print("    SUPABASE_URL=https://<your-project-ref>.supabase.co")
        print("    SUPABASE_KEY=<your-anon-or-service-key>")

    print(f"\n2. Neo4j URI: {settings.NEO4J_URI}")
    await connect_to_neo4j()
    if db_instance.neo4j_driver is not None:
        print("  [ONLINE] Connected to Neo4j Graph Database Driver.")
    else:
        print("  [OFFLINE / DEFERRED] Running NetworkX in-memory graph mode.")

    print("\n" + "=" * 60)

if __name__ == "__main__":
    asyncio.run(test_database())
