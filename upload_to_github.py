#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动上传股票报告到 GitHub
"""

import os
import json
from datetime import datetime
import subprocess

class GitHubUploader:
    """GitHub 上传器"""

    def __init__(self):
        self.repo_path = "/Users/wuzhiwei/WorkBuddy/Claw"
        self.remote_name = "origin"
        self.branch = "main"

    def git_add(self, files):
        """添加文件到 git"""
        cmd = ["git", "add"] + files
        subprocess.run(cmd, cwd=self.repo_path, check=True)

    def git_commit(self, message):
        """提交更改"""
        cmd = ["git", "commit", "-m", message]
        subprocess.run(cmd, cwd=self.repo_path, check=True)

    def git_push(self):
        """推送到远程仓库"""
        cmd = ["git", "push", self.remote_name, self.branch]
        subprocess.run(cmd, cwd=self.repo_path, check=True)

    def upload_latest_report(self):
        """上传最新报告"""
        print("=" * 60)
        print("开始上传最新报告到 GitHub")
        print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)

        # 查找最新的 JSON 报告
        reports_dir = os.path.join(self.repo_path, "stock_reports")
        json_files = [f for f in os.listdir(reports_dir) if f.endswith('.json')]

        if not json_files:
            print("未找到 JSON 报告文件")
            return

        # 按时间排序，获取最新的
        json_files.sort(reverse=True)
        latest_json = json_files[0]

        # 读取 JSON 文件
        json_path = os.path.join(reports_dir, latest_json)
        with open(json_path, 'r', encoding='utf-8') as f:
            report_data = json.load(f)

        print(f"最新报告: {latest_json}")
        print(f"日期: {report_data.get('date', 'N/A')}")
        print(f"A股数量: {len(report_data.get('aStocks', []))}")
        print(f"港股数量: {len(report_data.get('hkStocks', []))}")
        print(f"要闻数量: {len(report_data.get('news', []))}")

        # 更新 web-app 目录下的 data.json
        web_app_dir = os.path.join(self.repo_path, "web-app")
        data_file = os.path.join(web_app_dir, "data.json")

        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)

        print(f"\n已更新 {data_file}")

        # 提交并推送
        try:
            self.git_add([data_file])
            commit_message = f"更新股票报告 - {report_data.get('date', 'N/A')}"
            self.git_commit(commit_message)
            print("\n✓ Git 提交成功")

            self.git_push()
            print("✓ 推送到 GitHub 成功")

            print("\n" + "=" * 60)
            print("上传完成！")
            print("网页将在几分钟后更新")
            print("=" * 60)

        except subprocess.CalledProcessError as e:
            print(f"\n✗ Git 操作失败: {e}")
            print("请检查：")
            print("1. GitHub 仓库是否已创建")
            print("2. 是否已配置 git remote")
            print("3. 网络连接是否正常")


if __name__ == "__main__":
    uploader = GitHubUploader()
    uploader.upload_latest_report()
