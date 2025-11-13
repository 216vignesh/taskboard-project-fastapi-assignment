"""
API Test Script for TaskBoard FastAPI Application
Tests all endpoints including pagination, filtering, and CRUD operations
"""

import httpx
import json
import time
from typing import Optional, List, Dict, Any

BASE_URL = "http://localhost:8000"
TOTAL_TASKS_TO_CREATE = 15

class TaskBoardAPITester:
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.client = httpx.Client(timeout=10.0)
        self.category_ids = []
        self.tag_ids = []
        self.task_ids = []
    
    def print_section(self, title: str):
        print(f"\n{'='*60}")
        print(f"  {title}")
        print(f"{'='*60}\n")
    
    def print_result(self, test_name: str, status: str, response_data: Dict = None):
        color_code = "\033[92m" if status == "PASS" else "\033[91m"
        reset_code = "\033[0m"
        print(f"{color_code}[{status}]{reset_code} {test_name}")
        if response_data:
            print(f"   Response: {json.dumps(response_data, indent=2, default=str)}\n")
    
    def test_health_check(self):
        self.print_section("1. HEALTH CHECK")
        try:
            response = self.client.get(f"{self.base_url}/health")
            if response.status_code == 200:
                self.print_result("Health Check", "PASS", response.json())
                return True
            else:
                self.print_result("Health Check", "FAIL", {"status": response.status_code})
                return False
        except Exception as e:
            self.print_result("Health Check", "FAIL", {"error": str(e)})
            return False
    
    def test_create_categories(self):
        self.print_section("2. CREATE CATEGORIES")
        categories_data = [
            {"name": "Work", "description": "Work-related tasks"},
            {"name": "Personal", "description": "Personal tasks"},
            {"name": "Shopping", "description": "Shopping tasks"},
        ]
        
        for cat_data in categories_data:
            try:
                response = self.client.post(f"{self.base_url}/categories", json=cat_data)
                if response.status_code == 201:
                    cat_id = response.json()["id"]
                    self.category_ids.append(cat_id)
                    self.print_result(f"Create Category: {cat_data['name']}", "PASS", response.json())
                else:
                    self.print_result(f"Create Category: {cat_data['name']}", "FAIL", {"status": response.status_code})
            except Exception as e:
                self.print_result(f"Create Category: {cat_data['name']}", "FAIL", {"error": str(e)})
        
        print(f"Total categories created: {len(self.category_ids)}\n")
        return len(self.category_ids) > 0
    
    def test_list_categories(self):
        self.print_section("3. LIST CATEGORIES")
        try:
            response = self.client.get(f"{self.base_url}/categories")
            if response.status_code == 200:
                data = response.json()
                self.print_result("List Categories", "PASS", {"total": data.get("total"), "items_count": len(data.get("items", []))})
                return True
            else:
                self.print_result("List Categories", "FAIL", {"status": response.status_code})
                return False
        except Exception as e:
            self.print_result("List Categories", "FAIL", {"error": str(e)})
            return False
    
    def test_create_tags(self):
        self.print_section("4. CREATE TAGS")
        tags_data = [
            {"name": "urgent"},
            {"name": "important"},
            {"name": "bug"},
            {"name": "feature"},
            {"name": "documentation"},
        ]
        
        for tag_data in tags_data:
            try:
                response = self.client.post(f"{self.base_url}/tags", json=tag_data)
                if response.status_code == 201:
                    tag_id = response.json()["id"]
                    self.tag_ids.append(tag_id)
                    self.print_result(f"Create Tag: {tag_data['name']}", "PASS", response.json())
                else:
                    self.print_result(f"Create Tag: {tag_data['name']}", "FAIL", {"status": response.status_code})
            except Exception as e:
                self.print_result(f"Create Tag: {tag_data['name']}", "FAIL", {"error": str(e)})
        
        print(f"Total tags created: {len(self.tag_ids)}\n")
        return len(self.tag_ids) > 0
    
    def test_list_tags(self):
        self.print_section("5. LIST TAGS")
        try:
            response = self.client.get(f"{self.base_url}/tags")
            if response.status_code == 200:
                data = response.json()
                self.print_result("List Tags", "PASS", {"total": data.get("total"), "items_count": len(data.get("items", []))})
                return True
            else:
                self.print_result("List Tags", "FAIL", {"status": response.status_code})
                return False
        except Exception as e:
            self.print_result("List Tags", "FAIL", {"error": str(e)})
            return False
    
    def test_create_tasks(self):
        self.print_section(f"6. CREATE MULTIPLE TASKS ({TOTAL_TASKS_TO_CREATE} tasks)")
        
        if not self.category_ids or not self.tag_ids:
            print("Cannot create tasks: Categories or Tags not created\n")
            return False
        
        tasks_created = 0
        for i in range(TOTAL_TASKS_TO_CREATE):
            try:
                task_data = {
                    "title": f"Task {i+1}: Important Project",
                    "description": f"This is task number {i+1}. Need to complete this by end of week.",
                    "due_date": "2025-12-31",
                    "category_ids": [self.category_ids[i % len(self.category_ids)]],
                    "tag_ids": [self.tag_ids[i % len(self.tag_ids)]]
                }
                
                response = self.client.post(f"{self.base_url}/tasks", json=task_data)
                
                if response.status_code == 201:
                    task_id = response.json()["id"]
                    self.task_ids.append(task_id)
                    tasks_created += 1
                    
                    if (i + 1) % 5 == 0:
                        self.print_result(f"Create Task {i+1}", "PASS", {"id": task_id, "title": task_data["title"]})
                else:
                    self.print_result(f"Create Task {i+1}", "FAIL", {"status": response.status_code})
            except Exception as e:
                self.print_result(f"Create Task {i+1}", "FAIL", {"error": str(e)})
        
        print(f"\n✓ Successfully created {tasks_created} tasks\n")
        return tasks_created > 0
    
    def test_list_all_tasks(self):
        self.print_section("7. LIST ALL TASKS (First page only)")
        try:
            response = self.client.get(f"{self.base_url}/tasks?limit=5")
            if response.status_code == 200:
                data = response.json()
                self.print_result("List Tasks", "PASS", {"total": data.get("total"), "items_received": len(data.get("items", [])), "has_next_cursor": bool(data.get("next_cursor"))})
                return data
            else:
                self.print_result("List Tasks", "FAIL", {"status": response.status_code})
                return None
        except Exception as e:
            self.print_result("List Tasks", "FAIL", {"error": str(e)})
            return None
    
    def test_pagination(self):
        self.print_section("8. TEST PAGINATION (Cursor-based)")
        
        page_num = 1
        cursor = None
        all_tasks = []
        
        while True:
            try:
                params = {"limit": 3}
                if cursor:
                    params["cursor"] = cursor
                
                response = self.client.get(f"{self.base_url}/tasks", params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    items = data.get("items", [])
                    all_tasks.extend(items)
                    
                    print(f"Page {page_num}: {len(items)} items (Total so far: {len(all_tasks)})")
                    for item in items:
                        print(f"    - {item['title']} (Status: {item['status']})")
                    
                    next_cursor = data.get("next_cursor")
                    if not next_cursor:
                        print(f"\nPagination complete! Total items retrieved: {len(all_tasks)}\n")
                        break
                    
                    cursor = next_cursor
                    page_num += 1
                else:
                    print(f"Failed to fetch page {page_num}: {response.status_code}\n")
                    break
            except Exception as e:
                print(f"Error on page {page_num}: {str(e)}\n")
                break
        
        return len(all_tasks) > 0
    
    def test_get_single_task(self):
        self.print_section("9. GET SINGLE TASK")
        
        if not self.task_ids:
            print("No tasks available\n")
            return False
        
        task_id = self.task_ids[0] 
        
        try:
            response = self.client.get(f"{self.base_url}/tasks/{task_id}")
            if response.status_code == 200:
                data = response.json()
                self.print_result(f"Get Task {task_id[:8]}...", "PASS", {"title": data.get("title"), "status": data.get("status"), "categories": len(data.get("categories", [])), "tags": len(data.get("tags", []))})
                return True
            else:
                self.print_result("Get Task", "FAIL", {"status": response.status_code})
                return False
        except Exception as e:
            self.print_result("Get Task", "FAIL", {"error": str(e)})
            return False
    
    def test_update_task_status(self):
        self.print_section("10. UPDATE TASK STATUS")
        
        if not self.task_ids:
            print("No tasks available\n")
            return False
        
        task_id = self.task_ids[0] 
        new_status = "in_progress"
        
        try:
            response = self.client.patch(f"{self.base_url}/tasks/{task_id}/status", json={"status": new_status})
            if response.status_code == 200:
                self.print_result(f"Update Task Status to '{new_status}'", "PASS", response.json())
                return True
            else:
                self.print_result("Update Task Status", "FAIL", {"status": response.status_code})
                return False
        except Exception as e:
            self.print_result("Update Task Status", "FAIL", {"error": str(e)})
            return False
    
    def test_delete_task(self):
        self.print_section("11. DELETE TASK (Soft Delete)")
        
        if len(self.task_ids) < 2:
            print("Not enough tasks to delete\n")
            return False
        
        task_id = self.task_ids[-1] 
        
        try:
            response = self.client.delete(f"{self.base_url}/tasks/{task_id}")
            if response.status_code == 204:
                self.print_result(f"Delete Task {task_id[:8]}...", "PASS", {"message": "Task soft-deleted successfully"})
                return True
            else:
                self.print_result("Delete Task", "FAIL", {"status": response.status_code})
                return False
        except Exception as e:
            self.print_result("Delete Task", "FAIL", {"error": str(e)})
            return False
    
    def test_update_category(self):
        self.print_section("12. UPDATE CATEGORY")
        
        if not self.category_ids:
            print("No categories available\n")
            return False
        
        category_id = self.category_ids[0]
        update_data = {"name": "Work Updated", "description": "Updated work-related tasks"}
        
        try:
            response = self.client.patch(f"{self.base_url}/categories/{category_id}", json=update_data)
            if response.status_code == 200:
                self.print_result(f"Update Category", "PASS", response.json())
                return True
            else:
                self.print_result("Update Category", "FAIL", {"status": response.status_code})
                return False
        except Exception as e:
            self.print_result("Update Category", "FAIL", {"error": str(e)})
            return False
    
    def test_update_tag(self):
        self.print_section("13. UPDATE TAG")
        
        if not self.tag_ids:
            print("❌ No tags available\n")
            return False
        
        tag_id = self.tag_ids[0]  # ✅ FIXED: Get FIRST element with 
        update_data = {"name": "very-urgent"}
        
        try:
            response = self.client.patch(f"{self.base_url}/tags/{tag_id}", json=update_data)
            if response.status_code == 200:
                self.print_result(f"Update Tag", "PASS", response.json())
                return True
            else:
                self.print_result("Update Tag", "FAIL", {"status": response.status_code})
                return False
        except Exception as e:
            self.print_result("Update Tag", "FAIL", {"error": str(e)})
            return False
    
    def run_all_tests(self):
        print("\n" + "="*60)
        print("  TaskBoard API Comprehensive Test Suite")
        print("="*60)
        print(f"Base URL: {self.base_url}")
        print(f"Total tasks to create: {TOTAL_TASKS_TO_CREATE}")
        print("="*60 + "\n")
        
        results = {
            "Health Check": self.test_health_check(),
            "Create Categories": self.test_create_categories(),
            "List Categories": self.test_list_categories(),
            "Create Tags": self.test_create_tags(),
            "List Tags": self.test_list_tags(),
            "Create Tasks": self.test_create_tasks(),
            "List All Tasks": self.test_list_all_tasks() is not None,
            "Pagination": self.test_pagination(),
            "Get Single Task": self.test_get_single_task(),
            "Update Task Status": self.test_update_task_status(),
            "Delete Task": self.test_delete_task(),
            "Update Category": self.test_update_category(),
            "Update Tag": self.test_update_tag(),
        }
        
        self.print_test_summary(results)
        self.client.close()
    
    def print_test_summary(self, results: Dict[str, bool]):
        self.print_section("TEST SUMMARY")
        
        total = len(results)
        passed = sum(1 for v in results.values() if v)
        failed = total - passed
        
        for test_name, passed_status in results.items():
            status = "✓ PASS" if passed_status else "✗ FAIL"
            color_code = "\033[92m" if passed_status else "\033[91m"
            reset_code = "\033[0m"
            print(f"{color_code}[{status}]{reset_code} {test_name}")
        
        print(f"\n{'='*60}")
        print(f"Total: {total} | Passed: {passed} | Failed: {failed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    print("Starting TaskBoard API Tests...\n")
    print("Make sure MongoDB and FastAPI server are running!")
    print(f"Server URL: {BASE_URL}\n")
    
    time.sleep(1)
    
    tester = TaskBoardAPITester(BASE_URL)
    tester.run_all_tests()
