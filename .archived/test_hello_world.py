
import sys
import os

# プロジェクトルートをパスに追加
sys.path.append("/home/ryu/projects/multi-ai-orchestrium")

from examples.eva_tetris import hello_world

print("=== Testing hello_world() ===")
try:
    result = hello_world()
    print(f"Result type: {type(result)}")
    print(f"Status: {result.get('status')}")
    print(f"System Info: {result.get('system_info')}")
    
    if result.get('status') == 'ok' and isinstance(result.get('system_info'), dict):
        print("=== Test PASSED ===")
    else:
        print("=== Test FAILED: Invalid response structure ===")
except Exception as e:
    print(f"=== Test FAILED with exception: {e} ===")
