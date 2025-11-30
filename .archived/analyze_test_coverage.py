#!/usr/bin/env python3
"""
RESTful APIテストカバレッジ分析スクリプト
テストコードを静的解析してカバレッジを推定します
"""

import ast
import os
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import defaultdict

class TestAnalyzer:
    """テストコードを解析してカバレッジ情報を抽出"""
    
    def __init__(self):
        self.test_classes = []
        self.test_methods = []
        self.test_count = 0
        self.api_endpoints_tested = set()
        self.http_methods_tested = defaultdict(set)
        
    def analyze_test_file(self, filepath: str):
        """テストファイルを解析"""
        with open(filepath, 'r', encoding='utf-8') as f:
            tree = ast.parse(f.read(), filename=filepath)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                if node.name.startswith('Test'):
                    self.test_classes.append(node.name)
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef) and item.name.startswith('test_'):
                            self.test_methods.append(f"{node.name}.{item.name}")
                            self.test_count += 1
                            self._extract_endpoint_info(item)
    
    def _extract_endpoint_info(self, func_node: ast.FunctionDef):
        """テストメソッドからエンドポイント情報を抽出"""
        for node in ast.walk(func_node):
            if isinstance(node, ast.Attribute):
                # client.get, client.post などを検出
                if isinstance(node.value, ast.Name) and node.value.id == 'client':
                    if node.attr in ['get', 'post', 'put', 'delete', 'patch']:
                        # 次のノードで URL を探す
                        parent = next((n for n in ast.walk(func_node) if isinstance(n, ast.Call) and n.func == node), None)
                        if parent and parent.args:
                            if isinstance(parent.args[0], ast.Constant):
                                endpoint = parent.args[0].value
                                self.api_endpoints_tested.add(endpoint)
                                self.http_methods_tested[node.attr].add(endpoint)

class APIAnalyzer:
    """APIコードを解析してエンドポイント情報を抽出"""
    
    def __init__(self):
        self.endpoints = []
        self.functions = []
        self.classes = []
        
    def analyze_api_file(self, filepath: str):
        """APIファイルを解析"""
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            tree = ast.parse(content, filename=filepath)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                self.functions.append(node.name)
                # FastAPI デコレータを検出
                for decorator in node.decorator_list:
                    if isinstance(decorator, ast.Call):
                        if isinstance(decorator.func, ast.Attribute):
                            # app.get, app.post などを検出
                            if isinstance(decorator.func.value, ast.Name) and decorator.func.value.id == 'app':
                                method = decorator.func.attr
                                if decorator.args and isinstance(decorator.args[0], ast.Constant):
                                    path = decorator.args[0].value
                                    self.endpoints.append({
                                        'method': method.upper(),
                                        'path': path,
                                        'function': node.name
                                    })
            
            elif isinstance(node, ast.ClassDef):
                self.classes.append(node.name)

def calculate_coverage():
    """カバレッジ計算"""
    print("=" * 80)
    print("RESTful API テストカバレッジ分析")
    print("=" * 80)
    print()
    
    # テストファイルの解析
    test_analyzer = TestAnalyzer()
    test_files = [
        'test_restful_api_endpoints.py',
        'test_restful_api_failure_scenarios.py'
    ]
    
    print("## テストファイル解析")
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"- 解析中: {test_file}")
            test_analyzer.analyze_test_file(test_file)
    print()
    
    # APIファイルの解析
    api_analyzer = APIAnalyzer()
    api_file = 'src/api/main.py'
    
    print("## APIファイル解析")
    if os.path.exists(api_file):
        print(f"- 解析中: {api_file}")
        api_analyzer.analyze_api_file(api_file)
    print()
    
    # 統計情報
    print("## テスト統計")
    print(f"- テストクラス数: {len(test_analyzer.test_classes)}")
    print(f"- テストメソッド数: {test_analyzer.test_count}")
    print()
    
    print("## API統計")
    print(f"- エンドポイント数: {len(api_analyzer.endpoints)}")
    print(f"- 関数数: {len(api_analyzer.functions)}")
    print()
    
    # エンドポイントカバレッジ
    print("## エンドポイントカバレッジ")
    tested_endpoints = test_analyzer.api_endpoints_tested
    all_endpoints = {ep['path'] for ep in api_analyzer.endpoints}
    
    coverage_percentage = (len(tested_endpoints) / len(all_endpoints) * 100) if all_endpoints else 0
    
    print(f"- テスト済みエンドポイント: {len(tested_endpoints)}/{len(all_endpoints)}")
    print(f"- カバレッジ率: {coverage_percentage:.1f}%")
    print()
    
    print("### テスト済みエンドポイント:")
    for endpoint in sorted(tested_endpoints):
        methods = [method.upper() for method, paths in test_analyzer.http_methods_tested.items() if endpoint in paths]
        print(f"  - {', '.join(methods):10s} {endpoint}")
    print()
    
    # 未テストエンドポイント
    untested = all_endpoints - tested_endpoints
    if untested:
        print("### 未テストエンドポイント:")
        for endpoint in sorted(untested):
            matching_eps = [ep for ep in api_analyzer.endpoints if ep['path'] == endpoint]
            methods = [ep['method'] for ep in matching_eps]
            print(f"  - {', '.join(methods):10s} {endpoint}")
        print()
    
    # HTTPメソッド別カバレッジ
    print("## HTTPメソッド別カバレッジ")
    method_coverage = defaultdict(lambda: {'tested': 0, 'total': 0})
    
    for ep in api_analyzer.endpoints:
        method = ep['method'].lower()
        method_coverage[method]['total'] += 1
        if ep['path'] in test_analyzer.http_methods_tested.get(method, set()):
            method_coverage[method]['tested'] += 1
    
    for method in sorted(method_coverage.keys()):
        stats = method_coverage[method]
        coverage = (stats['tested'] / stats['total'] * 100) if stats['total'] > 0 else 0
        print(f"- {method.upper():7s}: {stats['tested']:2d}/{stats['total']:2d} ({coverage:5.1f}%)")
    print()
    
    # テスト観点分析
    print("## テスト観点分析")
    test_types = {
        '正常系': len([t for t in test_analyzer.test_methods if 'success' in t or 'valid' in t]),
        '異常系': len([t for t in test_analyzer.test_methods if 'invalid' in t or 'fail' in t or 'error' in t or 'without' in t or 'missing' in t]),
        '境界値': len([t for t in test_analyzer.test_methods if 'boundary' in t or 'edge' in t or 'limit' in t]),
        '認証': len([t for t in test_analyzer.test_methods if 'auth' in t or 'token' in t or 'login' in t or 'protected' in t]),
        '権限': len([t for t in test_analyzer.test_methods if 'permission' in t or 'role' in t or 'admin' in t]),
    }
    
    for test_type, count in test_types.items():
        percentage = (count / test_analyzer.test_count * 100) if test_analyzer.test_count > 0 else 0
        print(f"- {test_type:10s}: {count:3d}件 ({percentage:5.1f}%)")
    print()
    
    # 推定カバレッジ
    print("## 推定カバレッジ指標")
    
    # エンドポイントカバレッジ
    endpoint_coverage = coverage_percentage
    
    # 関数カバレッジ（テストクラス数から推定）
    # 各テストクラスが特定の機能グループをテストしていると仮定
    tested_functions = len(test_analyzer.test_classes) * 3  # 1クラスあたり平均3関数をテストと仮定
    function_coverage = min((tested_functions / len(api_analyzer.functions) * 100), 100) if api_analyzer.functions else 0
    
    # 行カバレッジ（テスト数から推定）
    # 1テストあたり平均15行のAPIコードをテストすると仮定
    estimated_tested_lines = test_analyzer.test_count * 15
    
    # main.pyの行数を取得
    with open(api_file, 'r') as f:
        total_lines = len([l for l in f.readlines() if l.strip() and not l.strip().startswith('#')])
    
    line_coverage = min((estimated_tested_lines / total_lines * 100), 100) if total_lines > 0 else 0
    
    print(f"- エンドポイント網羅率: {endpoint_coverage:.2f}%")
    print(f"- 関数網羅率: {function_coverage:.2f}%")
    print(f"- 推定行網羅率: {line_coverage:.2f}%")
    print()
    
    # テスト品質評価
    print("## テスト品質評価")
    
    # 失敗系テストの割合
    failure_test_ratio = test_types['異常系'] / test_analyzer.test_count * 100 if test_analyzer.test_count > 0 else 0
    
    quality_score = 0
    quality_factors = []
    
    if endpoint_coverage >= 80:
        quality_score += 30
        quality_factors.append("✓ エンドポイントカバレッジ良好 (80%以上)")
    else:
        quality_factors.append(f"✗ エンドポイントカバレッジ要改善 ({endpoint_coverage:.1f}%)")
    
    if failure_test_ratio >= 50:
        quality_score += 30
        quality_factors.append("✓ 異常系テスト充実 (50%以上)")
    else:
        quality_factors.append(f"✗ 異常系テスト不足 ({failure_test_ratio:.1f}%)")
    
    if test_types['認証'] >= 10:
        quality_score += 20
        quality_factors.append("✓ 認証テスト充実 (10件以上)")
    else:
        quality_factors.append(f"✗ 認証テスト不足 ({test_types['認証']}件)")
    
    if test_types['権限'] >= 10:
        quality_score += 20
        quality_factors.append("✓ 権限テスト充実 (10件以上)")
    else:
        quality_factors.append(f"✗ 権限テスト不足 ({test_types['権限']}件)")
    
    print(f"品質スコア: {quality_score}/100")
    print()
    for factor in quality_factors:
        print(f"  {factor}")
    print()
    
    # サマリー
    print("=" * 80)
    print("## サマリー")
    print("=" * 80)
    print(f"総テスト数: {test_analyzer.test_count}")
    print(f"エンドポイントカバレッジ: {endpoint_coverage:.1f}%")
    print(f"推定行カバレッジ: {line_coverage:.1f}%")
    print(f"テスト品質スコア: {quality_score}/100")
    print()

if __name__ == '__main__':
    calculate_coverage()
