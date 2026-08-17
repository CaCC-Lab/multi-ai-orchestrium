#!/usr/bin/env python3
"""
Comprehensive Test Suite for Todo List Application
Role: Tester-QA
AI: Cursor

Test Coverage:
- 基本機能テスト (追加・削除・一覧表示)
- エッジケーステスト
- エラーハンドリングテスト
- パフォーマンステスト
- 統合テスト
"""

import pytest
import sys
import os
from io import StringIO

# プロジェクトルートをパスに追加
sys.path.insert(0, '/home/ryu/projects/multi-ai-orchestrium')

from todo_list import TodoList


# ============================================================================
# 基本機能テスト
# ============================================================================

class TestTodoListBasicFunctionality:
    """Todoリストの基本機能テスト"""
    
    def test_init_creates_empty_list(self):
        """初期化時に空のリストが作成されることを確認"""
        todo = TodoList()
        assert len(todo.todos) == 0
        assert todo.next_id == 1
    
    def test_add_single_task(self):
        """単一のタスクを追加できることを確認"""
        todo = TodoList()
        task_id = todo.add("Buy milk")
        
        assert task_id == 1
        assert len(todo.todos) == 1
        assert todo.todos[0]['task'] == "Buy milk"
        assert todo.todos[0]['id'] == 1
        assert todo.todos[0]['completed'] == False
    
    def test_add_multiple_tasks(self):
        """複数のタスクを追加できることを確認"""
        todo = TodoList()
        
        id1 = todo.add("Task 1")
        id2 = todo.add("Task 2")
        id3 = todo.add("Task 3")
        
        assert id1 == 1
        assert id2 == 2
        assert id3 == 3
        assert len(todo.todos) == 3
    
    def test_add_returns_correct_id(self):
        """追加時に正しいIDが返されることを確認"""
        todo = TodoList()
        
        task_id = todo.add("Important task")
        assert task_id == 1
        assert todo.todos[0]['id'] == task_id
    
    def test_delete_existing_task(self):
        """存在するタスクを削除できることを確認"""
        todo = TodoList()
        task_id = todo.add("Task to delete")
        
        result = todo.delete(task_id)
        
        assert result == True
        assert len(todo.todos) == 0
    
    def test_delete_nonexistent_task(self):
        """存在しないタスクの削除がFalseを返すことを確認"""
        todo = TodoList()
        result = todo.delete(999)
        
        assert result == False
    
    def test_delete_from_multiple_tasks(self):
        """複数のタスクから特定のタスクを削除できることを確認"""
        todo = TodoList()
        id1 = todo.add("Task 1")
        id2 = todo.add("Task 2")
        id3 = todo.add("Task 3")
        
        result = todo.delete(id2)
        
        assert result == True
        assert len(todo.todos) == 2
        remaining_ids = [t['id'] for t in todo.todos]
        assert id2 not in remaining_ids
        assert id1 in remaining_ids
        assert id3 in remaining_ids
    
    def test_display_with_tasks(self, capsys):
        """タスクがある場合の表示を確認"""
        todo = TodoList()
        todo.add("Task 1")
        todo.add("Task 2")
        
        todo.display()
        captured = capsys.readouterr()
        
        assert "--- Todo List ---" in captured.out
        assert "Task 1" in captured.out
        assert "Task 2" in captured.out
    
    def test_display_empty_list(self, capsys):
        """空のリストの表示を確認"""
        todo = TodoList()
        todo.display()
        
        captured = capsys.readouterr()
        assert "Your todo list is empty!" in captured.out
    
    def test_mark_completed(self):
        """タスクを完了としてマークできることを確認"""
        todo = TodoList()
        task_id = todo.add("Complete me")
        
        result = todo.mark_completed(task_id)
        
        assert result == True
        assert todo.todos[0]['completed'] == True
    
    def test_mark_completed_nonexistent(self):
        """存在しないタスクの完了マークがFalseを返すことを確認"""
        todo = TodoList()
        result = todo.mark_completed(999)
        
        assert result == False


# ============================================================================
# エッジケーステスト
# ============================================================================

class TestTodoListEdgeCases:
    """エッジケースのテスト"""
    
    def test_add_empty_string(self):
        """空文字列を追加できることを確認（制限なし）"""
        todo = TodoList()
        task_id = todo.add("")
        
        assert len(todo.todos) == 1
        assert todo.todos[0]['task'] == ""
    
    def test_add_whitespace_only(self):
        """空白のみのタスクを追加できることを確認"""
        todo = TodoList()
        task_id = todo.add("   ")
        
        assert len(todo.todos) == 1
        assert todo.todos[0]['task'] == "   "
    
    def test_add_very_long_task(self):
        """非常に長いタスクを追加できることを確認"""
        todo = TodoList()
        long_task = "A" * 10000
        task_id = todo.add(long_task)
        
        assert len(todo.todos) == 1
        assert len(todo.todos[0]['task']) == 10000
    
    def test_add_unicode_characters(self):
        """Unicode文字を含むタスクを追加できることを確認"""
        todo = TodoList()
        unicode_task = "買い物 🛒 📝"
        task_id = todo.add(unicode_task)
        
        assert todo.todos[0]['task'] == unicode_task
    
    def test_add_special_characters(self):
        """特殊文字を含むタスクを追加できることを確認"""
        todo = TodoList()
        special_task = "Task with @#$%^&*() characters"
        task_id = todo.add(special_task)
        
        assert todo.todos[0]['task'] == special_task
    
    def test_delete_first_task(self):
        """最初のタスクを削除できることを確認"""
        todo = TodoList()
        id1 = todo.add("First")
        id2 = todo.add("Second")
        id3 = todo.add("Third")
        
        todo.delete(id1)
        
        assert len(todo.todos) == 2
        assert todo.todos[0]['id'] == id2
        assert todo.todos[1]['id'] == id3
    
    def test_delete_last_task(self):
        """最後のタスクを削除できることを確認"""
        todo = TodoList()
        id1 = todo.add("First")
        id2 = todo.add("Second")
        id3 = todo.add("Third")
        
        todo.delete(id3)
        
        assert len(todo.todos) == 2
        assert todo.todos[0]['id'] == id1
        assert todo.todos[1]['id'] == id2
    
    def test_delete_all_tasks_sequentially(self):
        """すべてのタスクを順次削除できることを確認"""
        todo = TodoList()
        ids = [todo.add(f"Task {i}") for i in range(5)]
        
        for task_id in ids:
            result = todo.delete(task_id)
            assert result == True
        
        assert len(todo.todos) == 0
    
    def test_id_increments_after_deletion(self):
        """削除後もIDが正しくインクリメントされることを確認"""
        todo = TodoList()
        
        id1 = todo.add("Task 1")
        id2 = todo.add("Task 2")
        todo.delete(id1)
        id3 = todo.add("Task 3")
        
        assert id1 == 1
        assert id2 == 2
        assert id3 == 3  # IDは削除されても継続してインクリメント
    
    def test_add_task_after_deleting_all(self):
        """すべて削除後に新しいタスクを追加できることを確認"""
        todo = TodoList()
        
        id1 = todo.add("Task 1")
        todo.delete(id1)
        id2 = todo.add("Task 2")
        
        assert len(todo.todos) == 1
        assert id2 == 2
    
    def test_display_with_completed_tasks(self, capsys):
        """完了済みタスクが正しく表示されることを確認"""
        todo = TodoList()
        id1 = todo.add("Pending task")
        id2 = todo.add("Completed task")
        
        todo.mark_completed(id2)
        todo.display()
        
        captured = capsys.readouterr()
        assert "[ ]" in captured.out  # 未完了マーク
        assert "[✓]" in captured.out  # 完了マーク


# ============================================================================
# パフォーマンステスト
# ============================================================================

class TestTodoListPerformance:
    """パフォーマンステスト"""
    
    def test_add_100_tasks(self):
        """100個のタスクを追加できることを確認"""
        todo = TodoList()
        
        for i in range(100):
            todo.add(f"Task {i+1}")
        
        assert len(todo.todos) == 100
        assert todo.next_id == 101
    
    def test_add_1000_tasks_performance(self):
        """1000個のタスクを追加するパフォーマンステスト"""
        import time
        
        todo = TodoList()
        start = time.time()
        
        for i in range(1000):
            todo.add(f"Task {i+1}")
        
        elapsed = time.time() - start
        
        assert len(todo.todos) == 1000
        assert elapsed < 1.0  # 1秒以内に完了すること
    
    def test_delete_from_large_list(self):
        """大量のタスクから削除できることを確認"""
        todo = TodoList()
        
        # 100個のタスクを追加
        for i in range(100):
            todo.add(f"Task {i+1}")
        
        # 中間のタスクを削除
        result = todo.delete(50)
        
        assert result == True
        assert len(todo.todos) == 99
    
    def test_mark_completed_in_large_list(self):
        """大量のタスクから特定のタスクを完了としてマークできることを確認"""
        todo = TodoList()
        
        # 100個のタスクを追加
        for i in range(100):
            todo.add(f"Task {i+1}")
        
        # 中間のタスクを完了としてマーク
        result = todo.mark_completed(50)
        
        assert result == True
        completed_tasks = [t for t in todo.todos if t['completed']]
        assert len(completed_tasks) == 1


# ============================================================================
# 統合テスト
# ============================================================================

class TestTodoListIntegration:
    """実際の使用シナリオを想定した統合テスト"""
    
    def test_typical_user_workflow(self):
        """典型的なユーザーワークフローのテスト"""
        todo = TodoList()
        
        # タスクを追加
        id1 = todo.add("Buy groceries")
        id2 = todo.add("Clean house")
        id3 = todo.add("Pay bills")
        
        # 1つのタスクを完了
        todo.mark_completed(id1)
        
        # 1つのタスクを削除
        todo.delete(id2)
        
        # 最終状態を確認
        assert len(todo.todos) == 2
        assert todo.todos[0]['id'] == id1
        assert todo.todos[0]['completed'] == True
        assert todo.todos[1]['id'] == id3
        assert todo.todos[1]['completed'] == False
    
    def test_add_complete_delete_cycle(self):
        """追加→完了→削除のサイクルテスト"""
        todo = TodoList()
        
        # タスクを追加
        task_id = todo.add("Morning routine")
        assert len(todo.todos) == 1
        
        # 完了としてマーク
        result = todo.mark_completed(task_id)
        assert result == True
        
        # 削除
        result = todo.delete(task_id)
        assert result == True
        assert len(todo.todos) == 0
    
    def test_multiple_sessions_simulation(self):
        """複数セッションをシミュレート"""
        todo = TodoList()
        
        # セッション1: 3つのタスクを追加
        ids_session1 = [
            todo.add("Session 1 - Task 1"),
            todo.add("Session 1 - Task 2"),
            todo.add("Session 1 - Task 3"),
        ]
        
        # セッション2: 1つ完了、1つ削除、2つ追加
        todo.mark_completed(ids_session1[0])
        todo.delete(ids_session1[1])
        ids_session2 = [
            todo.add("Session 2 - Task 1"),
            todo.add("Session 2 - Task 2"),
        ]
        
        # 最終状態を確認
        assert len(todo.todos) == 4
        completed_count = sum(1 for t in todo.todos if t['completed'])
        assert completed_count == 1
    
    def test_empty_list_operations(self):
        """空のリストに対する操作のテスト"""
        todo = TodoList()
        
        # 空のリストから削除を試みる
        result = todo.delete(1)
        assert result == False
        
        # 空のリストで完了マークを試みる
        result = todo.mark_completed(1)
        assert result == False
        
        # 空のリストを表示
        todo.display()  # エラーが発生しないことを確認
        
        # タスクを追加して正常に動作することを確認
        task_id = todo.add("First task")
        assert len(todo.todos) == 1


# ============================================================================
# データ整合性テスト
# ============================================================================

class TestTodoListDataIntegrity:
    """データ整合性のテスト"""
    
    def test_ids_are_unique(self):
        """すべてのIDがユニークであることを確認"""
        todo = TodoList()
        
        ids = [todo.add(f"Task {i}") for i in range(50)]
        
        # IDの重複がないことを確認
        assert len(ids) == len(set(ids))
    
    def test_ids_are_sequential(self):
        """IDが連続していることを確認"""
        todo = TodoList()
        
        ids = [todo.add(f"Task {i}") for i in range(10)]
        
        for i, task_id in enumerate(ids, start=1):
            assert task_id == i
    
    def test_task_structure_integrity(self):
        """タスクの構造が正しいことを確認"""
        todo = TodoList()
        task_id = todo.add("Test task")
        
        task = todo.todos[0]
        
        # 必須フィールドが存在することを確認
        assert 'id' in task
        assert 'task' in task
        assert 'completed' in task
        
        # フィールドの型が正しいことを確認
        assert isinstance(task['id'], int)
        assert isinstance(task['task'], str)
        assert isinstance(task['completed'], bool)
    
    def test_next_id_increments_correctly(self):
        """next_idが正しくインクリメントされることを確認"""
        todo = TodoList()
        
        initial_next_id = todo.next_id
        todo.add("Task 1")
        
        assert todo.next_id == initial_next_id + 1
        
        todo.add("Task 2")
        assert todo.next_id == initial_next_id + 2
    
    def test_deletion_preserves_other_tasks(self):
        """削除が他のタスクに影響しないことを確認"""
        todo = TodoList()
        
        id1 = todo.add("Task 1")
        id2 = todo.add("Task 2")
        id3 = todo.add("Task 3")
        
        task2_before = todo.todos[1].copy()
        task3_before = todo.todos[2].copy()
        
        # Task 1を削除
        todo.delete(id1)
        
        # Task 2とTask 3が変更されていないことを確認
        assert todo.todos[0] == task2_before
        assert todo.todos[1] == task3_before


# ============================================================================
# エラーハンドリングテスト
# ============================================================================

class TestTodoListErrorHandling:
    """エラーハンドリングのテスト"""
    
    def test_delete_negative_id(self):
        """負のIDでの削除がFalseを返すことを確認"""
        todo = TodoList()
        todo.add("Task 1")
        
        result = todo.delete(-1)
        assert result == False
    
    def test_delete_zero_id(self):
        """ID 0での削除がFalseを返すことを確認"""
        todo = TodoList()
        todo.add("Task 1")
        
        result = todo.delete(0)
        assert result == False
    
    def test_mark_completed_negative_id(self):
        """負のIDでの完了マークがFalseを返すことを確認"""
        todo = TodoList()
        todo.add("Task 1")
        
        result = todo.mark_completed(-1)
        assert result == False
    
    def test_mark_completed_zero_id(self):
        """ID 0での完了マークがFalseを返すことを確認"""
        todo = TodoList()
        todo.add("Task 1")
        
        result = todo.mark_completed(0)
        assert result == False
    
    def test_multiple_deletions_same_id(self):
        """同じIDを複数回削除しようとした場合の動作を確認"""
        todo = TodoList()
        task_id = todo.add("Task to delete")
        
        result1 = todo.delete(task_id)
        result2 = todo.delete(task_id)
        
        assert result1 == True
        assert result2 == False


# ============================================================================
# メインテスト実行
# ============================================================================

if __name__ == "__main__":
    # pytestを詳細モードで実行
    exit_code = pytest.main([
        __file__,
        "-v",
        "--tb=short",
        "--color=yes",
        "-ra"  # すべてのテスト結果のサマリーを表示
    ])
    
    sys.exit(exit_code)
