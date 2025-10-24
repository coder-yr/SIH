"""
System Health and Configuration Verification Script
"""
import os
import sys
import importlib.util
from pathlib import Path

def check_python_version():
    """Check Python version compatibility"""
    version = sys.version_info
    print(f"🐍 Python Version: {version.major}.{version.minor}.{version.micro}")
    if version.major >= 3 and version.minor >= 7:
        print("✅ Python version is compatible")
        return True
    else:
        print("❌ Python version too old (requires 3.7+)")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'fastapi', 'uvicorn', 'pydantic', 'motor', 
        'aiofiles', 'pypdf', 'pdfplumber', 'pytest'
    ]
    
    print("📦 Checking Dependencies:")
    all_good = True
    for package in required_packages:
        try:
            spec = importlib.util.find_spec(package)
            if spec:
                print(f"   ✅ {package}")
            else:
                print(f"   ❌ {package} - Not found")
                all_good = False
        except ImportError:
            print(f"   ❌ {package} - Import error")
            all_good = False
    
    return all_good

def check_project_structure():
    """Check if project structure is correct"""
    base_path = Path("D:/yash/SIH/25185/backend")
    required_dirs = [
        "app", "app/api", "app/core", "app/services", 
        "app/models", "tests"
    ]
    required_files = [
        "main.py", "app/main.py", "app/core/config.py",
        "app/services/file_service.py", "app/services/pdf_service.py"
    ]
    
    print("🏗️  Checking Project Structure:")
    all_good = True
    
    for dir_path in required_dirs:
        full_path = base_path / dir_path
        if full_path.exists():
            print(f"   ✅ {dir_path}/")
        else:
            print(f"   ❌ {dir_path}/ - Missing")
            all_good = False
    
    for file_path in required_files:
        full_path = base_path / file_path
        if full_path.exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} - Missing")
            all_good = False
    
    return all_good

def check_configuration():
    """Check configuration settings"""
    print("⚙️  Checking Configuration:")
    try:
        # Add the backend directory to Python path for imports
        sys.path.insert(0, "D:/yash/SIH/25185/backend")
        
        from app.core.config import settings
        
        print(f"   📝 Project Name: {settings.PROJECT_NAME}")
        print(f"   🌐 API Version: {settings.API_V1_STR}")
        print(f"   📂 Upload Folder: {settings.UPLOAD_FOLDER}")
        print(f"   📏 Max File Size: {settings.MAX_FILE_SIZE / (1024*1024):.1f}MB")
        print(f"   📋 Allowed Extensions: {settings.ALLOWED_EXTENSIONS}")
        print("   ✅ Configuration loaded successfully")
        return True
    except Exception as e:
        print(f"   ❌ Configuration error: {e}")
        return False

def check_upload_directory():
    """Check if upload directory exists and is writable"""
    upload_dir = Path("D:/yash/SIH/25185/backend/uploads")
    print("📁 Checking Upload Directory:")
    
    if not upload_dir.exists():
        try:
            upload_dir.mkdir(parents=True)
            print(f"   ✅ Created upload directory: {upload_dir}")
        except Exception as e:
            print(f"   ❌ Cannot create upload directory: {e}")
            return False
    else:
        print(f"   ✅ Upload directory exists: {upload_dir}")
    
    # Test write permissions
    try:
        test_file = upload_dir / "test_write.tmp"
        test_file.write_text("test")
        test_file.unlink()
        print("   ✅ Directory is writable")
        return True
    except Exception as e:
        print(f"   ❌ Directory not writable: {e}")
        return False

def main():
    """Run all system checks"""
    print("🔍 DPR System Health Check")
    print("=" * 50)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Project Structure", check_project_structure),
        ("Configuration", check_configuration),
        ("Upload Directory", check_upload_directory)
    ]
    
    results = []
    for check_name, check_func in checks:
        print(f"\n{check_name}:")
        try:
            success = check_func()
            results.append((check_name, success))
        except Exception as e:
            print(f"   ❌ Error during {check_name}: {e}")
            results.append((check_name, False))
    
    print("\n" + "=" * 50)
    print("📋 System Health Summary:")
    
    passed = 0
    for check_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {status}: {check_name}")
        if success:
            passed += 1
    
    total = len(results)
    print(f"\n🎯 Overall Health: {passed}/{total} checks passed")
    
    if passed == total:
        print("🎉 System is healthy and ready for production!")
    else:
        print("⚠️  Some issues detected. Please resolve them before deployment.")
    
    return passed == total

if __name__ == "__main__":
    main()