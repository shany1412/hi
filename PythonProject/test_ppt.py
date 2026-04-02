"""测试PPT生成功能"""

from app.services.ppt_generator import PPTGenerator

def main():
    print("=" * 50)
    print("测试PPT生成功能")
    print("=" * 50)
    
    generator = PPTGenerator()
    
    requirement = "做一个勾股定理的课件，重点是证明过程，适合初中生，风格活泼"
    
    print(f"\n需求: {requirement}")
    print("\n正在生成PPT，请稍候...")
    
    result = generator.generate(requirement)
    
    print("\n" + "=" * 50)
    print("生成结果:")
    print("=" * 50)
    print(f"✅ 成功: {result['success']}")
    print(f"📄 文件名: {result['file_name']}")
    print(f"📂 保存路径: {result['file_path']}")
    print(f"📊 页数: {result['slide_count']}")
    print(f"📏 文件大小: {result['file_size'] / 1024:.1f} KB")
    print(f"🎯 标题: {result['title']}")
    print(f"👥 教学对象: {result['target_audience']}")
    print(f"⏱️ 课时: {result['duration']}")

if __name__ == "__main__":
    main()