"""
VTU Results Fetcher using Selenium
Automates the process of fetching results from results.vtu.ac.in
"""
import time
import re
import warnings
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, UnexpectedAlertPresentException
from captcha_solver import CaptchaSolver
from sgpa_calculator import SGPACalculator
import json

# Suppress SSL warnings
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class VTUResultsFetcher:
    def __init__(self, headless=False):
        """Initialize the VTU Results Fetcher"""
        self.base_url = "https://results.vtu.ac.in"
        self.driver = None
        self._captcha_solver = None  # Lazy initialization
        self.headless = headless
    
    @property
    def captcha_solver(self):
        """Lazy load captcha solver only when needed"""
        if self._captcha_solver is None:
            self._captcha_solver = CaptchaSolver()
        return self._captcha_solver
        
    def setup_driver(self):
        """Set up Chrome WebDriver with options"""
        from selenium.webdriver.chrome.service import Service
        import os
        
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Use local chromedriver from backend folder
        script_dir = os.path.dirname(os.path.abspath(__file__))
        backend_dir = os.path.dirname(script_dir)
        chromedriver_path = os.path.join(backend_dir, 'chromedriver.exe')
        
        service = Service(chromedriver_path)
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.maximize_window()
        print("✓ Chrome WebDriver initialized")
        
    def get_available_exams(self):
        """Fetch the list of available exams from the main page"""
        try:
            self.driver.get(self.base_url)
            print(f"✓ Navigating to {self.base_url}")
            
            # Wait for the exam list to load
            wait = WebDriverWait(self.driver, 10)
            wait.until(EC.presence_of_element_located((By.ID, "webc")))
            
            # Find all exam panels
            exam_panels = self.driver.find_elements(By.CSS_SELECTOR, ".panel-heading[onclick]")
            
            exams = []
            for idx, panel in enumerate(exam_panels, 1):
                exam_name = panel.text.strip()
                onclick_attr = panel.get_attribute('onclick')
                
                # Extract URL from onclick attribute
                url_match = re.search(r"window\.open\('([^']+)'", onclick_attr)
                if url_match:
                    exam_url = url_match.group(1)
                    exams.append({
                        'id': idx,
                        'name': exam_name,
                        'url': exam_url
                    })
            
            print(f"✓ Found {len(exams)} available exams")
            return exams
            
        except Exception as e:
            print(f"✗ Error fetching exams: {str(e)}")
            return []
    
    def select_exam(self, exam_url):
        """Navigate to the selected exam page"""
        try:
            # Store the current window handle
            main_window = self.driver.current_window_handle
            
            # Navigate to the exam URL
            full_url = f"{self.base_url}/{exam_url}" if not exam_url.startswith('http') else exam_url
            self.driver.get(full_url)
            print(f"✓ Navigating to exam: {full_url}")
            
            time.sleep(2)
            
            # Check if new window/tab was opened
            if len(self.driver.window_handles) > 1:
                # Switch to the new window
                for handle in self.driver.window_handles:
                    if handle != main_window:
                        self.driver.switch_to.window(handle)
                        print("✓ Switched to new tab")
                        break
            
            return True
            
        except Exception as e:
            print(f"✗ Error selecting exam: {str(e)}")
            return False
    
    def get_exam_types_and_branches(self):
        """
        Get exam types (tabs) and branches (sub-exams) from the current page
        Returns: {'types': [...], 'branches': {...}}
        """
        try:
            time.sleep(2)
            result = {'types': [], 'branches': {}}
            
            # Get exam types (tabs like CBCS, CBCS - RV Updated)
            try:
                tabs = self.driver.find_elements(By.CSS_SELECTOR, ".logmod__tabs li")
                for tab in tabs:
                    tab_id = tab.get_attribute('data-tabtar')
                    tab_text = tab.text.strip()
                    if tab_text:
                        result['types'].append({
                            'id': tab_id,
                            'name': tab_text
                        })
                print(f"✓ Found {len(result['types'])} exam types")
            except Exception as e:
                print(f"⚠️  No exam types found: {e}")
            
            # Get branches for each type
            for exam_type in result['types']:
                tab_id = exam_type['id']
                branches = []
                
                try:
                    # Find panels in this tab
                    tab_selector = f".logmod__tab.{tab_id}"
                    panels = self.driver.find_elements(By.CSS_SELECTOR, f"{tab_selector} .panel-heading[onclick]")
                    
                    for i, panel in enumerate(panels):
                        onclick_attr = panel.get_attribute('onclick')
                        text = panel.text.strip()
                        
                        # Clean up text (remove arrow images text)
                        clean_text = re.sub(r'Click here for (updated results of |results of )?', '', text, flags=re.IGNORECASE)
                        clean_text = re.sub(r'\s+', ' ', clean_text).strip()
                        
                        # Use a combination of tab_id, index, and text as unique identifier
                        # This ensures each branch option is truly unique
                        unique_id = f"{tab_id}:{i}:{clean_text}"
                        
                        branches.append({
                            'name': clean_text,
                            'url': unique_id,  # Use unique ID as the URL
                            'tab_id': tab_id,
                            'index': i,
                            'onclick': onclick_attr
                        })
                    
                    result['branches'][exam_type['id']] = branches
                    print(f"✓ Found {len(branches)} branches for {exam_type['name']}")
                    
                except Exception as e:
                    print(f"⚠️  Error getting branches for {exam_type['id']}: {e}")
                    result['branches'][exam_type['id']] = []
            
            return result
            
        except Exception as e:
            print(f"✗ Error getting exam types and branches: {str(e)}")
            return {'types': [], 'branches': {}}
    
    def check_page_type(self):
        """
        Check if the current page requires another exam selection or USN input
        Returns: 'exam_selection' or 'usn_input'
        """
        try:
            time.sleep(2)
            
            # Check for USN input field
            try:
                usn_field = self.driver.find_element(By.NAME, "lns")
                print("✓ Detected USN input page")
                return 'usn_input'
            except NoSuchElementException:
                pass
            
            # Check for exam type tabs (CBCS selection page)
            try:
                tabs = self.driver.find_elements(By.CSS_SELECTOR, ".logmod__tabs li")
                if len(tabs) > 0:
                    print("✓ Detected exam type selection page")
                    return 'exam_type_selection'
            except NoSuchElementException:
                pass
            
            # Check for exam selection panels
            try:
                exam_panels = self.driver.find_elements(By.CSS_SELECTOR, ".panel-heading[onclick]")
                if len(exam_panels) > 0:
                    print("✓ Detected another exam selection page")
                    return 'exam_selection'
            except NoSuchElementException:
                pass
            
            return 'unknown'
            
        except Exception as e:
            print(f"✗ Error checking page type: {str(e)}")
            return 'unknown'
    
    def select_branch(self, branch_unique_id):
        """Navigate to a specific branch by clicking its panel using the unique ID"""
        try:
            print(f"🔍 Looking for branch with unique ID: {branch_unique_id}")
            
            # Parse the unique ID: "tab_id:index:name"
            parts = branch_unique_id.split(':', 2)
            if len(parts) != 3:
                print(f"✗ Invalid branch ID format: {branch_unique_id}")
                return False
            
            tab_id, index_str, branch_name = parts
            target_index = int(index_str)
            
            print(f"   Tab: {tab_id}, Index: {target_index}, Name: {branch_name}")
            
            # Store current window
            main_window = self.driver.current_window_handle
            
            # Find panels in the specific tab
            tab_selector = f".logmod__tab.{tab_id}"
            panels = self.driver.find_elements(By.CSS_SELECTOR, f"{tab_selector} .panel-heading[onclick]")
            print(f"🔍 Found {len(panels)} panels in tab {tab_id}")
            
            if target_index < len(panels):
                panel = panels[target_index]
                panel_text = panel.text.strip()
                onclick_attr = panel.get_attribute('onclick')
                
                print(f"✓ Found target panel at index {target_index}: '{panel_text}'")
                print(f"   onclick: {onclick_attr}")
                
                panel.click()
                print(f"✓ Clicked branch panel")
                time.sleep(2)
                
                # Switch to new window if opened
                if len(self.driver.window_handles) > 1:
                    for handle in self.driver.window_handles:
                        if handle != main_window:
                            self.driver.switch_to.window(handle)
                            print("✓ Switched to new window")
                            break
                
                return True
            else:
                print(f"✗ Index {target_index} out of range (found {len(panels)} panels)")
                return False
            
        except Exception as e:
            import traceback
            print(f"✗ Error selecting branch: {str(e)}")
            print(f"   Traceback: {traceback.format_exc()}")
            return False
    
    def select_first_branch_in_type(self, exam_type):
        """Navigate to the first branch in a specific exam type (e.g., CBCS or CBCS-RV)"""
        try:
            print(f"🔍 Looking for first branch in type: {exam_type}")
            
            # Store current window
            main_window = self.driver.current_window_handle
            
            # Find the first panel in the specific tab
            tab_selector = f".logmod__tab.{exam_type}"
            panels = self.driver.find_elements(By.CSS_SELECTOR, f"{tab_selector} .panel-heading[onclick]")
            
            if len(panels) == 0:
                print(f"✗ No branches found in type: {exam_type}")
                return False
            
            # Click the first panel
            panel = panels[0]
            panel_text = panel.text.strip()
            onclick_attr = panel.get_attribute('onclick')
            
            print(f"✓ Found first branch: '{panel_text}'")
            print(f"   onclick: {onclick_attr}")
            
            panel.click()
            print(f"✓ Clicked branch panel")
            time.sleep(2)
            
            # Switch to new window if opened
            if len(self.driver.window_handles) > 1:
                for handle in self.driver.window_handles:
                    if handle != main_window:
                        self.driver.switch_to.window(handle)
                        print("✓ Switched to new window")
                        break
            
            return True
            
        except Exception as e:
            import traceback
            print(f"✗ Error selecting first branch: {str(e)}")
            print(f"   Traceback: {traceback.format_exc()}")
            return False
    
    def download_captcha(self):
        """Download the captcha image and return bytes"""
        try:
            # Find captcha image
            captcha_img = self.driver.find_element(By.CSS_SELECTOR, "img[src*='captcha']")
            captcha_src = captcha_img.get_attribute('src')
            
            print(f"🔍 Captcha src attribute: {captcha_src}")
            
            # Method 1: Try getting as base64 screenshot of the element
            try:
                captcha_base64 = captcha_img.screenshot_as_base64
                import base64
                captcha_bytes = base64.b64decode(captcha_base64)
                print(f"✓ Captcha image captured via screenshot ({len(captcha_bytes)} bytes)")
                
                if captcha_bytes and len(captcha_bytes) > 0:
                    return captcha_bytes
            except Exception as e:
                print(f"⚠️  Screenshot method failed: {str(e)}")
            
            # Method 2: Try getting via JavaScript (canvas method)
            try:
                print("🔍 Trying JavaScript canvas method...")
                captcha_base64 = self.driver.execute_script("""
                    var img = arguments[0];
                    var canvas = document.createElement('canvas');
                    canvas.width = img.naturalWidth;
                    canvas.height = img.naturalHeight;
                    var ctx = canvas.getContext('2d');
                    ctx.drawImage(img, 0, 0);
                    return canvas.toDataURL('image/png').split(',')[1];
                """, captcha_img)
                
                if captcha_base64:
                    import base64
                    captcha_bytes = base64.b64decode(captcha_base64)
                    print(f"✓ Captcha image captured via canvas ({len(captcha_bytes)} bytes)")
                    
                    if captcha_bytes and len(captcha_bytes) > 0:
                        return captcha_bytes
            except Exception as e:
                print(f"⚠️  Canvas method failed: {str(e)}")
            
            # Method 3: Try HTTP request with full headers
            try:
                print("🔍 Trying HTTP request method...")
                # Build full URL if needed
                if captcha_src.startswith('/'):
                    current_url = self.driver.current_url
                    from urllib.parse import urlparse
                    parsed = urlparse(current_url)
                    captcha_url = f"{parsed.scheme}://{parsed.netloc}{captcha_src}"
                else:
                    captcha_url = captcha_src
                
                print(f"🔍 Captcha URL: {captcha_url}")
                
                # Get image as bytes with SSL verification disabled and cookies
                import requests
                session = requests.Session()
                session.verify = False
                
                # Add all browser cookies
                cookies = {cookie['name']: cookie['value'] for cookie in self.driver.get_cookies()}
                
                # Add user agent
                headers = {
                    'User-Agent': self.driver.execute_script("return navigator.userAgent;"),
                    'Referer': self.driver.current_url
                }
                
                response = session.get(captcha_url, cookies=cookies, headers=headers, verify=False)
                response.raise_for_status()
                
                captcha_bytes = response.content
                print(f"✓ Captcha downloaded via HTTP ({len(captcha_bytes)} bytes)")
                
                if captcha_bytes and len(captcha_bytes) > 0:
                    return captcha_bytes
            except Exception as e:
                print(f"⚠️  HTTP method failed: {str(e)}")
            
            print("✗ All captcha download methods failed!")
            return None
            
        except Exception as e:
            import traceback
            print(f"✗ Error downloading captcha: {str(e)}")
            print(f"✗ Traceback: {traceback.format_exc()}")
            return None
    
    def submit_usn_and_captcha(self, usn, max_retries=3):
        """Submit USN and solve captcha to fetch results"""
        for attempt in range(max_retries):
            try:
                print(f"\n{'='*50}")
                print(f"Attempt {attempt + 1} of {max_retries}")
                print(f"{'='*50}")
                
                # Wait for page to load
                wait = WebDriverWait(self.driver, 10)
                
                # Find and fill USN field
                usn_field = wait.until(EC.presence_of_element_located((By.NAME, "lns")))
                usn_field.clear()
                usn_field.send_keys(usn)
                print(f"✓ USN entered: {usn}")
                
                # Download and solve captcha
                captcha_bytes = self.download_captcha()
                print(f"🔍 download_captcha() returned: {type(captcha_bytes)}, value={captcha_bytes is not None}")
                
                if not captcha_bytes:
                    print(f"✗ Failed to download captcha (captcha_bytes is {captcha_bytes})")
                    continue
                
                print(f"🔍 Calling captcha_solver.solve() with {len(captcha_bytes)} bytes...")
                captcha_text = self.captcha_solver.solve(captcha_bytes)
                print(f"🔍 captcha_solver.solve() returned: {captcha_text}")
                
                if not captcha_text:
                    print("✗ Failed to solve captcha")
                    continue
                
                # Fill captcha field
                captcha_field = self.driver.find_element(By.NAME, "captchacode")
                captcha_field.clear()
                captcha_field.send_keys(captcha_text)
                print(f"✓ Captcha entered: {captcha_text}")
                
                # Click submit button
                submit_btn = self.driver.find_element(By.ID, "submit")
                submit_btn.click()
                print("✓ Form submitted")
                
                time.sleep(3)
                
                # Check for alerts (invalid USN or wrong captcha)
                try:
                    alert = self.driver.switch_to.alert
                    alert_text = alert.text
                    alert.accept()
                    
                    if "not available" in alert_text.lower() or "invalid" in alert_text.lower():
                        return {'error': 'invalid_usn', 'message': alert_text}
                    else:
                        print(f"⚠️ Alert: {alert_text}")
                        continue
                        
                except:
                    # No alert means success
                    print("✓ Form submitted successfully")
                    return {'success': True}
                
            except UnexpectedAlertPresentException as e:
                try:
                    alert = self.driver.switch_to.alert
                    alert_text = alert.text
                    alert.accept()
                    print(f"⚠️ Alert: {alert_text}")
                    
                    if "not available" in alert_text.lower() or "invalid" in alert_text.lower():
                        return {'error': 'invalid_usn', 'message': alert_text}
                except:
                    pass
                    
            except Exception as e:
                print(f"✗ Error in attempt {attempt + 1}: {str(e)}")
                
        return {'error': 'max_retries', 'message': 'Failed to submit form after maximum retries'}
    
    def extract_results(self, fetch_details=True):
        """Extract results from the results page"""
        try:
            wait = WebDriverWait(self.driver, 10)
            
            # Wait for results table to load
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "divTable")))
            print("✓ Results page loaded")
            
            # Extract student info
            student_info = {}
            try:
                # This varies by VTU page structure, adjust selectors as needed
                page_text = self.driver.page_source
                # Extract basic info from page
                student_info['usn'] = re.search(r'USN\s*:\s*(\w+)', page_text, re.IGNORECASE)
                student_info['name'] = re.search(r'Name\s*:\s*([^<\n]+)', page_text, re.IGNORECASE)
                
                if student_info['usn']:
                    student_info['usn'] = student_info['usn'].group(1).strip()
                if student_info['name']:
                    student_info['name'] = student_info['name'].group(1).strip()
            except:
                pass
            
            # Extract semester info
            semester = None
            try:
                sem_div = self.driver.find_element(By.XPATH, "//div[contains(text(), 'Semester :')]")
                semester = re.search(r'Semester\s*:\s*(\d+)', sem_div.text)
                if semester:
                    semester = int(semester.group(1))
            except:
                pass
            
            # Extract subject results
            subjects = []
            subject_rows = self.driver.find_elements(By.CSS_SELECTOR, ".divTableRow")[1:]  # Skip header
            
            for row in subject_rows:
                cells = row.find_elements(By.CLASS_NAME, "divTableCell")
                if len(cells) >= 6:
                    subject = {
                        'code': cells[0].text.strip(),
                        'name': cells[1].text.strip(),
                        'internal': int(cells[2].text.strip()) if cells[2].text.strip().isdigit() else 0,
                        'external': int(cells[3].text.strip()) if cells[3].text.strip().isdigit() else 0,
                        'total': int(cells[4].text.strip()) if cells[4].text.strip().isdigit() else 0,
                        'result': cells[5].text.strip(),
                        'date': cells[6].text.strip() if len(cells) > 6 else ''
                    }
                    subjects.append(subject)
            
            print(f"✓ Extracted {len(subjects)} subjects")
            
            # Prepare results data
            results = {
                'student_info': student_info,
                'semester': semester,
                'subjects': subjects
            }
            
            if fetch_details:
                # Calculate SGPA and statistics
                subjects_for_sgpa = [{'total_marks': s['total']} for s in subjects]
                sgpa_data = SGPACalculator.calculate_sgpa(subjects_for_sgpa)
                
                # Count passed and failed subjects
                passed = [s for s in subjects if s['result'].upper() == 'P']
                failed = [s for s in subjects if s['result'].upper() in ['F', 'A']]
                
                # Add colors to subjects
                for subject in subjects:
                    subject['color'] = SGPACalculator.get_marks_color(subject['total'])
                    subject['grade'], subject['grade_point'] = SGPACalculator.marks_to_grade(subject['total'])
                
                # Performance message
                failed_subjects = [{'name': s['name'], 'code': s['code']} for s in failed]
                performance_msg = SGPACalculator.get_performance_message(
                    sgpa_data['sgpa'], failed_subjects
                )
                
                results['analysis'] = {
                    'sgpa': sgpa_data['sgpa'],
                    'total_marks': sgpa_data['total_marks'],
                    'total_subjects': len(subjects),
                    'passed_subjects': len(passed),
                    'failed_subjects': len(failed),
                    'failed_subject_names': failed_subjects,
                    'performance_message': performance_msg
                }
                
                print(f"\n{'='*50}")
                print(f"SGPA: {sgpa_data['sgpa']}")
                print(f"Total Marks: {sgpa_data['total_marks']}")
                print(f"Passed: {len(passed)} | Failed: {len(failed)}")
                print(f"{performance_msg}")
                print(f"{'='*50}\n")
            
            return results
            
        except Exception as e:
            print(f"✗ Error extracting results: {str(e)}")
            return None
    
    def download_result(self):
        """Click print button to download/print the result"""
        try:
            print_btn = self.driver.find_element(By.CSS_SELECTOR, "input[onclick='window.print();']")
            print_btn.click()
            print("✓ Print dialog opened")
            time.sleep(2)
            return True
        except Exception as e:
            print(f"✗ Error opening print dialog: {str(e)}")
            return False
    
    def check_timeout(self):
        """Check if the page has timed out and redirected"""
        try:
            current_url = self.driver.current_url
            if current_url == self.base_url or 'index' in current_url.lower():
                return True
            return False
        except:
            return False
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            print("✓ Browser closed")


def main():
    """Main function for testing"""
    fetcher = VTUResultsFetcher(headless=False)
    
    try:
        # Setup driver
        fetcher.setup_driver()
        
        # Get available exams
        exams = fetcher.get_available_exams()
        
        if not exams:
            print("No exams found!")
            return
        
        # Display exams
        print("\n" + "="*50)
        print("AVAILABLE EXAMS:")
        print("="*50)
        for exam in exams:
            print(f"{exam['id']}. {exam['name']}")
        print("="*50 + "\n")
        
        # User selects exam
        exam_choice = int(input("Select exam number: "))
        selected_exam = next((e for e in exams if e['id'] == exam_choice), None)
        
        if not selected_exam:
            print("Invalid exam selection!")
            return
        
        # Navigate to exam
        fetcher.select_exam(selected_exam['url'])
        
        # Check page type
        page_type = fetcher.check_page_type()
        
        if page_type == 'exam_selection':
            # Another exam selection required
            sub_exams = fetcher.get_available_exams()
            print("\n" + "="*50)
            print("SELECT EXAM TYPE:")
            print("="*50)
            for exam in sub_exams:
                print(f"{exam['id']}. {exam['name']}")
            print("="*50 + "\n")
            
            sub_exam_choice = int(input("Select exam type: "))
            selected_sub_exam = next((e for e in sub_exams if e['id'] == sub_exam_choice), None)
            
            if selected_sub_exam:
                fetcher.select_exam(selected_sub_exam['url'])
        
        # Get USN from user
        usn = input("\nEnter USN (e.g., 4PA23CS102): ").strip().upper()
        
        # Validate USN format
        usn_pattern = r'^\d[A-Z]{2}\d{2}[A-Z]{2}\d{3}$'
        if not re.match(usn_pattern, usn):
            print("✗ Invalid USN format! Expected format: #@@##@@###")
            return
        
        # Submit form
        result = fetcher.submit_usn_and_captcha(usn)
        
        if 'error' in result:
            print(f"\n✗ Error: {result['message']}")
            return
        
        # Extract results
        print("\n" + "="*50)
        print("FETCHING RESULTS...")
        print("="*50 + "\n")
        
        fetch_details = input("Fetch detailed analysis? (y/n): ").lower() == 'y'
        results = fetcher.extract_results(fetch_details=fetch_details)
        
        if results:
            print("\n✓ Results fetched successfully!")
            print(json.dumps(results, indent=2))
            
            # Ask if user wants to download
            download = input("\nDownload result? (y/n): ").lower() == 'y'
            if download:
                fetcher.download_result()
        
        # Keep browser open for a while
        input("\nPress Enter to close browser...")
        
    finally:
        fetcher.close()


if __name__ == "__main__":
    main()
