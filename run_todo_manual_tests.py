#!/usr/bin/env python3
"""
Todo List Manual Test Script
Role: Tester-QA
AI: Cursor

このスクリプトは、自動テストの制約がある場合でも、
手動でテストを実行し、結果を確認できるようにします。
"""

import sys
import os

# プロジェクトルートをパスに追加
sys.path.insert(0, '/home/ryu/projects/multi-ai-orchestrium')

from todo_list import TodoList


class TestRunner:
    """テスト実行と結果記録のためのクラス"""
    
    def __init__(self):
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        self.test_results = []
    
    def run_test(self, test_name, test_func):
        """単一のテストを実行"""
        self.total_tests += 1
        try:
            test_func()
            self.passed_tests += 1
            self.test_results.append((test_name, "PASS", None))
            print(f"  ✓ {test_name}")
        except AssertionError as e:
            self.failed_tests += 1
            self.test_results.append((test_name, "FAIL", str(e)))
            print(f"  ✗ {test_name}: {e}")
        except Exception as e:
            self.failed_tests += 1
            self.test_results.append((test_name, "ERROR", str(e)))
            print(f"  ✗ {test_name}: ERROR - {e}")
    
    def print_summary(self):
        """テスト結果のサマリーを表示"""
        print("\n" + "=" * 80)
        print("Test Summary")
        print("=" * 80)
        print(f"Total Tests: {self.total_tests}")
        print(f"Passed: {self.passed_tests} ({self.passed_tests/self.total_tests*100:.1f}%)")
        print(f"Failed: {self.failed_tests}")
        
        if self.failed_tests > 0:
            print("\nFailed Tests:")
            for name, status, error in self.test_results:
                if status != "PASS":
                    print(f"  - {name}: {error}")
        
        print("=" * 80)


def run_basic_functionality_tests(runner):
    """基本機能テスト"""
    print("\n" + "-" * 80)
    print("1. Basic Functionality Tests")
    print("-" * 80)
    
    # Test 1: 初期化
    def test_init():
        todo = TodoList()
        assert len(todo.todos) == 0
        assert todo.next_id == 1
    runner.run_test("初期化テスト", test_init)
    
    # Test 2: 単一タスク追加
    def test_add_single():
        todo = TodoList()
        task_id = todo.add("Buy milk")
        assert task_id == 1
        assert len(todo.todos) == 1
        assert todo.todos[0]['task'] == "Buy milk"
    runner.run_test("単一タスク追加", test_add_single)
    
    # Test 3: 複数タスク追加
    def test_add_multiple():
        todo = TodoList()
        id1 = todo.add("Task 1")
        id2 = todo.add("Task 2")
        id3 = todo.add("Task 3")
        assert id1 == 1 and id2 == 2 and id3 == 3
        assert len(todo.todos) == 3
    runner.run_test("複数タスク追加", test_add_multiple)
    
    # Test 4: タスク削除
    def test_delete():
        todo = TodoList()
        task_id = todo.add("Delete me")
        result = todo.delete(task_id)
        assert result == True
        assert len(todo.todos) == 0
    runner.run_test("タスク削除", test_delete)
    
    # Test 5: 存在しないタスクの削除
    def test_delete_nonexistent():
        todo = TodoList()
        result = todo.delete(999)
        assert result == False
    runner.run_test("存在しないタスクの削除", test_delete_nonexistent)
    
    # Test 6: 完了マーク
    def test_mark_completed():
        todo = TodoList()
        task_id = todo.add("Complete me")
        result = todo.mark_completed(task_id)
        assert result == True
        assert todo.todos[0]['completed'] == True
    runner.run_test("完了マーク", test_mark_completed)


def run_edge_case_tests(runner):
    """エッジケーステスト"""
    print("\n" + "-" * 80)
    print("2. Edge Case Tests")
    print("-" * 80)
    
    # Test 7: 空文字列
    def test_empty_string():
        todo = TodoList()
        task_id = todo.add("")
        assert len(todo.todos) == 1
    runner.run_test("空文字列の追加", test_empty_string)
    
    # Test 8: Unicode文字
    def test_unicode():
        todo = TodoList()
        task_id = todo.add("買い物 🛒")
        assert todo.todos[0]['task'] == "買い物 🛒"
    runner.run_test("Unicode文字の追加", test_unicode)
    
    # Test 9: 非常に長いタスク
    def test_long_task():
        todo = TodoList()
        long_task = "A" * 1000
        task_id = todo.add(long_task)
        assert len(todo.todos[0]['task']) == 1000
    runner.run_test("長文タスクの追加", test_long_task)
    
    # Test 10: 中央のタスク削除
    def test_delete_middle():
        todo = TodoList()
        id1 = todo.add("First")
        id2 = todo.add("Second")
        id3 = todo.add("Third")
        todo.delete(id2)
        assert len(todo.todos) == 2
        remaining_ids = [t['id'] for t in todo.todos]
        assert id2 not in remaining_ids
    runner.run_test("中央タスクの削除", test_delete_middle)
    
    # Test 11: IDの連続性
    def test_id_continuity():
        todo = TodoList()
        id1 = todo.add("Task 1")
        id2 = todo.add("Task 2")
        todo.delete(id1)
        id3 = todo.add("Task 3")
        assert id3 == 3  # IDは削除後も連続
    runner.run_test("削除後のID連続性", test_id_continuity)


def run_performance_tests(runner):
    """パフォーマンステスト"""
    print("\n" + "-" * 80)
    print("3. Performance Tests")
    print("-" * 80)
    
    # Test 12: 100タスク追加
    def test_100_tasks():
        todo = TodoList()
        for i in range(100):
            todo.add(f"Task {i+1}")
        assert len(todo.todos) == 100
    runner.run_test("100タスク追加", test_100_tasks)
    
    # Test 13: 1000タスク追加パフォーマンス
    def test_1000_tasks():
        import time
        todo = TodoList()
        start = time.time()
        for i in range(1000):
            todo.add(f"Task {i+1}")
        elapsed = time.time() - start
        assert len(todo.todos) == 1000
        assert elapsed < 1.0  # 1秒以内
        print(f" (実行時間: {elapsed*1000:.2f}ms)")
    runner.run_test("1000タスク追加パフォーマンス", test_1000_tasks)
    
    # Test 14: 大量データからの削除
    def test_delete_from_large():
        todo = TodoList()
        for i in range(100):
            todo.add(f"Task {i+1}")
        result = todo.delete(50)
        assert result == True
        assert len(todo.todos) == 99
    runner.run_test("大量データからの削除", test_delete_from_large)


def run_integration_tests(runner):
    """統合テスト"""
    print("\n" + "-" * 80)
    print("4. Integration Tests")
    print("-" * 80)
    
    # Test 15: 典型的なワークフロー
    def test_typical_workflow():
        todo = TodoList()
        
        # タスク追加
        id1 = todo.add("Buy groceries")
        id2 = todo.add("Clean house")
        id3 = todo.add("Pay bills")
        
        # 完了マーク
        todo.mark_completed(id1)
        
        # 削除
        todo.delete(id2)
        
        # 検証
        assert len(todo.todos) == 2
        assert todo.todos[0]['completed'] == True
        assert todo.todos[1]['completed'] == False
    runner.run_test("典型的なワークフロー", test_typical_workflow)
    
    # Test 16: 空リスト操作
    def test_empty_list_operations():
        todo = TodoList()
        
        # 空リストでの削除
        result1 = todo.delete(1)
        assert result1 == False
        
        # 空リストでの完了マーク
        result2 = todo.mark_completed(1)
        assert result2 == False
        
        # タスク追加後の動作確認
        task_id = todo.add("First task")
        assert len(todo.todos) == 1
    runner.run_test("空リスト操作", test_empty_list_operations)


def run_data_integrity_tests(runner):
    """データ整合性テスト"""
    print("\n" + "-" * 80)
    print("5. Data Integrity Tests")
    print("-" * 80)
    
    # Test 17: IDのユニーク性
    def test_unique_ids():
        todo = TodoList()
        ids = [todo.add(f"Task {i}") for i in range(50)]
        assert len(ids) == len(set(ids))  # 重複なし
    runner.run_test("IDのユニーク性", test_unique_ids)
    
    # Test 18: タスク構造の正当性
    def test_task_structure():
        todo = TodoList()
        task_id = todo.add("Test task")
        task = todo.todos[0]
        
        assert 'id' in task
        assert 'task' in task
        assert 'completed' in task
        assert isinstance(task['id'], int)
        assert isinstance(task['task'], str)
        assert isinstance(task['completed'], bool)
    runner.run_test("タスク構造の正当性", test_task_structure)
    
    # Test 19: 削除時の他タスク保護
    def test_deletion_preserves_others():
        todo = TodoList()
        id1 = todo.add("Task 1")
        id2 = todo.add("Task 2")
        id3 = todo.add("Task 3")
        
        task2_before = todo.todos[1].copy()
        task3_before = todo.todos[2].copy()
        
        todo.delete(id1)
        
        assert todo.todos[0] == task2_before
        assert todo.todos[1] == task3_before
    runner.run_test("削除時の他タスク保護", test_deletion_preserves_others)


def run_error_handling_tests(runner):
    """エラーハンドリングテスト"""
    print("\n" + "-" * 80)
    print("6. Error Handling Tests")
    print("-" * 80)
    
    # Test 20: 負のIDで削除
    def test_delete_negative_id():
        todo = TodoList()
        todo.add("Task 1")
        result = todo.delete(-1)
        assert result == False
    runner.run_test("負のIDで削除", test_delete_negative_id)
    
    # Test 21: ゼロIDで削除
    def test_delete_zero_id():
        todo = TodoList()
        todo.add("Task 1")
        result = todo.delete(0)
        assert result == False
    runner.run_test("ゼロIDで削除", test_delete_zero_id)
    
    # Test 22: 同じIDの複数回削除
    def test_multiple_deletions():
        todo = TodoList()
        task_id = todo.add("Delete me")
        result1 = todo.delete(task_id)
        result2 = todo.delete(task_id)
        assert result1 == True
        assert result2 == False
    runner.run_test("同じIDの複数回削除", test_multiple_deletions)


def main():
    """メインテスト実行"""
    print("=" * 80)
    print("Todo List - Manual Test Execution")
    print("Role: Tester-QA | AI: Cursor")
    print("=" * 80)
    
    runner = TestRunner()
    
    # 各テストカテゴリーを実行
    run_basic_functionality_tests(runner)
    run_edge_case_tests(runner)
    run_performance_tests(runner)
    run_integration_tests(runner)
    run_data_integrity_tests(runner)
    run_error_handling_tests(runner)
    
    # サマリー表示
    runner.print_summary()
    
    # 終了コード
    return 0 if runner.failed_tests == 0 else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
