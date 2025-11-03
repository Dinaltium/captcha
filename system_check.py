"""
System Check Script
Run this to verify all dependencies and setup are correct
"""
import sys
import os

def check_python_version():
    """Check if Python version is adequate"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print("✓ Python version: {}.{}.{} (OK)".format(version.major, version.minor, version.micro))
        return True
    else:
        print("✗ Python version: {}.{}.{} (Need 3.8+)".format(version.major, version.minor, version.micro))
        return False

def check_modules():
    """Check if required Python modules are installed"""
    required_modules = [
        'selenium',
        'tensorflow',
        'keras',
        'cv2',
        'PIL',
        'flask',
        'flask_cors',
        'numpy',
        'requests'
    ]
    
    all_ok = True
    for module in required_modules:
        try:
            __import__(module)
            print(f"✓ Module '{module}' installed")
        except ImportError:
            print(f"✗ Module '{module}' NOT installed")
            all_ok = False
    
    return all_ok

def check_files():
    """Check if required files exist"""
    required_files = [
        'captcha_model_best.keras',  # Updated to .keras format
        'char_to_int.json',
        'int_to_char.json',
        'vtu_results_fetcher.py',
        'captcha_solver.py',
        'sgpa_calculator.py',
        'api.py',
        'config.py'
    ]
    
    all_ok = True
    for file in required_files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"✓ File '{file}' exists ({size} bytes)")
        else:
            print(f"✗ File '{file}' NOT found")
            all_ok = False
    
    return all_ok

def check_chrome():
    """Check if Chrome browser is available"""
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        
        driver = webdriver.Chrome(options=options)
        driver.quit()
        print("✓ Chrome WebDriver working")
        return True
    except Exception as e:
        print(f"✗ Chrome WebDriver error: {str(e)}")
        return False

def check_model():
    """Check if captcha model can be loaded"""
    try:
        from captcha_solver import CaptchaSolver
        solver = CaptchaSolver()
        print("✓ Captcha model loaded successfully")
        return True
    except Exception as e:
        print(f"✗ Captcha model error: {str(e)}")
        return False

def check_frontend():
    """Check if frontend directory exists"""
    if os.path.exists('frontend'):
        print("✓ Frontend directory exists")
        if os.path.exists('frontend/package.json'):
            print("✓ Frontend package.json exists")
            return True
        else:
            print("✗ Frontend package.json NOT found")
            return False
    else:
        print("✗ Frontend directory NOT found")
        return False

def main():
    print("\n" + "="*50)
    print("VTU Results Fetcher - System Check")
    print("="*50 + "\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("Python Modules", check_modules),
        ("Required Files", check_files),
        ("Frontend Setup", check_frontend),
        ("Chrome WebDriver", check_chrome),
        ("Captcha Model", check_model),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n--- Checking {name} ---")
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"✗ Error during check: {str(e)}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*50)
    print("Summary")
    print("="*50)
    
    all_passed = all(result for _, result in results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{name}: {status}")
    
    print("="*50)
    
    if all_passed:
        print("\n✅ All checks passed! You're ready to run the application.")
        print("\nNext steps:")
        print("1. Start backend: python api.py")
        print("2. Start frontend: cd frontend && npm run dev")
        print("3. Open http://localhost:5173 in browser")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("- Install dependencies: pip install -r requirements.txt")
        print("- Install frontend: cd frontend && npm install")
        print("- Download Chrome browser if not installed")
        print("- Ensure model files are in the correct location")
    
    print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    main()
