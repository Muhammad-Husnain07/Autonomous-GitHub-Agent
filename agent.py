#!/usr/bin/env python3
"""
Autonomous GitHub Agent - Entry Point
"""

import os
import sys
from main import Agent

if __name__ == "__main__":
    try:
        agent = Agent()
        agent.run()
    except Exception as e:
        print(f"Agent error: {e}")
        sys.exit(1)