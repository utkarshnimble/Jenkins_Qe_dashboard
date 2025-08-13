import requests
from urllib.parse import unquote
import streamlit as st
from datetime import datetime, timezone
import random
import re
import os
import glob
import tempfile
import zipfile
import shutil
from bs4 import BeautifulSoup
from src.config import DashboardConfig
from requests.auth import HTTPBasicAuth


def extract_folder_from_url(url):
    try:
        path = url.split("/job/")[1:]
        folder_path = "/".join(path[:-1])
        return unquote(folder_path) if folder_path else "/"
    except IndexError:
        return "/"


def is_test_job(job_name):
    """
    Professional test job detection using configuration.
    Uses environment variables for exclude words and keywords.
    """
    if not job_name:
        return False
    
    job_name_lower = job_name.lower()
    
    # Check if job name contains any excluded words from config
    for word in DashboardConfig.TEST_JOB_EXCLUDE_WORDS:
        if word.strip() and word.strip() in job_name_lower:
            return False
    
    # Check if job name contains any test keywords from config
    for keyword in DashboardConfig.TEST_JOB_KEYWORDS:
        if keyword.strip() and keyword.strip() in job_name_lower:
            return True
    
    return False


def parse_cucumber_report_html(html_content, report_name="unknown"):
    """
    Parse actual cucumber HTML report content to extract real test results.
    """
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find the stats table
        stats_table = soup.find('table', class_='stats-table')
        if not stats_table:
            return None
        
        # Find the data row (skip header rows)
        data_rows = stats_table.find('tbody')
        if not data_rows:
            return None
        
        row = data_rows.find('tr')
        if not row:
            return None
        
        cells = row.find_all('td')
        if len(cells) < 12:  # Ensure we have enough cells
            return None
        
        # Extract data according to the HTML structure
        # Columns: Feature, Steps(Pass,Fail,Skip,Pend,Undef,Total), Scenarios(Pass,Fail,Total), Duration, Status
        try:
            feature_name = cells[0].get_text(strip=True)
            
            # Steps data
            passed_steps = int(cells[1].get_text(strip=True) or 0)
            failed_steps = int(cells[2].get_text(strip=True) or 0)
            skipped_steps = int(cells[3].get_text(strip=True) or 0)
            pending_steps = int(cells[4].get_text(strip=True) or 0)
            undefined_steps = int(cells[5].get_text(strip=True) or 0)
            total_steps = int(cells[6].get_text(strip=True) or 0)
            
            # Scenarios data
            passed_scenarios = int(cells[7].get_text(strip=True) or 0)
            failed_scenarios = int(cells[8].get_text(strip=True) or 0)
            total_scenarios = int(cells[9].get_text(strip=True) or 0)
            
            # Duration and status
            duration_text = cells[10].get_text(strip=True)
            status = cells[11].get_text(strip=True)
            
            # Parse duration to milliseconds
            duration_ms = parse_duration_to_ms(duration_text)
            
            # Calculate pass rates
            scenario_pass_rate = (passed_scenarios / total_scenarios * 100) if total_scenarios > 0 else 0
            step_pass_rate = (passed_steps / total_steps * 100) if total_steps > 0 else 0
            
            # For features, we'll assume 1 feature per report file
            # Status tells us if the feature passed or failed
            total_features = 1
            passed_features = 1 if status.lower() == 'passed' else 0
            failed_features = 1 if status.lower() == 'failed' else 0
            feature_pass_rate = (passed_features / total_features * 100) if total_features > 0 else 0
            
            return {
                'feature_name': feature_name,
                'total_scenarios': total_scenarios,
                'passed_scenarios': passed_scenarios,
                'failed_scenarios': failed_scenarios,
                'scenario_pass_rate': round(scenario_pass_rate, 1),
                'total_features': total_features,
                'passed_features': passed_features,
                'failed_features': failed_features,
                'feature_pass_rate': round(feature_pass_rate, 1),
                'total_steps': total_steps,
                'passed_steps': passed_steps,
                'failed_steps': failed_steps,
                'skipped_steps': skipped_steps,
                'step_pass_rate': round(step_pass_rate, 1),
                'duration_ms': duration_ms,
                'status': status,
                'report_source': report_name
            }
        except (ValueError, IndexError) as e:
            print(f"Error parsing HTML data from {report_name}: {e}")
            return None
    
    except Exception as e:
        print(f"Error parsing HTML content from {report_name}: {e}")
        return None


def parse_duration_to_ms(duration_text):
    """
    Parse duration text like '6:18.283' to milliseconds.
    """
    try:
        if ':' in duration_text:
            # Format: "6:18.283" (minutes:seconds.milliseconds)
            parts = duration_text.split(':')
            minutes = int(parts[0])
            sec_parts = parts[1].split('.')
            seconds = int(sec_parts[0])
            milliseconds = int(sec_parts[1]) if len(sec_parts) > 1 else 0
            
            total_ms = (minutes * 60 * 1000) + (seconds * 1000) + milliseconds
            return total_ms
        else:
            # Try to parse as seconds
            return int(float(duration_text) * 1000)
    except:
        return 0


def download_and_extract_build_archive(job_url, build_number, auth):
    """
    Download the complete build archive.zip and extract cucumber reports.
    This ensures we get ALL data even from failed/terminated builds.
    """
    try:
        # Construct the archive download URL - build_url already contains the build number
        if job_url.endswith('/'):
            archive_url = f"{job_url}artifact/*zip*/archive.zip"
        else:
            # If job_url already contains build number, just append artifact path
            if f"/{build_number}/" in job_url or job_url.endswith(f"/{build_number}"):
                archive_url = f"{job_url}/artifact/*zip*/archive.zip"
            else:
                archive_url = f"{job_url}{build_number}/artifact/*zip*/archive.zip"
        
        print(f"Downloading build archive from: {archive_url}")
        
        # Download the archive
        response = requests.get(archive_url, auth=auth, timeout=120)
        if response.status_code != 200:
            print(f"Failed to download archive for build {build_number}: {response.status_code}")
            return []
        
        # Create temporary directory for extraction
        temp_dir = tempfile.mkdtemp(prefix=f"jenkins_build_{build_number}_")
        archive_path = os.path.join(temp_dir, "archive.zip")
        
        try:
            # Save the zip file
            with open(archive_path, 'wb') as f:
                f.write(response.content)
            
            # Extract the zip file
            with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # Find cucumber report files in the extracted archive
            cucumber_reports = []
            archive_dir = os.path.join(temp_dir, "archive")
            
            if os.path.exists(archive_dir):
                # Look for cucumber reports in target directory
                for root, dirs, files in os.walk(archive_dir):
                    for file in files:
                        if (file.startswith('report-feature') and 
                            file.endswith('.html') and 
                            'target' in root):
                            full_path = os.path.join(root, file)
                            cucumber_reports.append({
                                'fileName': file,
                                'fullPath': full_path,
                                'relativePath': os.path.relpath(full_path, archive_dir)
                            })
            
            print(f"✅ Extracted {len(cucumber_reports)} cucumber reports from build {build_number} archive")
            return cucumber_reports, temp_dir
            
        except Exception as e:
            print(f"Error extracting archive for build {build_number}: {e}")
            # Clean up on error
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir, ignore_errors=True)
            return [], None
            
    except Exception as e:
        print(f"Error downloading archive for build {build_number}: {e}")
        return [], None


def get_real_cucumber_data_from_archive(job_url, build_number, auth):
    """
    Get real cucumber test data by downloading and parsing the complete build archive.
    This works even for failed/terminated builds.
    """
    try:
        # Download and extract the complete build archive
        cucumber_reports, temp_dir = download_and_extract_build_archive(job_url, build_number, auth)
        
        if not cucumber_reports or not temp_dir:
            return None
        
        try:
            # Parse all cucumber reports and aggregate results
            total_scenarios = 0
            passed_scenarios = 0
            failed_scenarios = 0
            total_features = 0
            passed_features = 0
            failed_features = 0
            total_steps = 0
            passed_steps = 0
            failed_steps = 0
            skipped_steps = 0
            total_duration_ms = 0
            feature_details = []
            processed_features = set()
            
            for report_info in cucumber_reports:
                # Avoid duplicate features
                feature_id = report_info['fileName']
                if feature_id in processed_features:
                    continue
                processed_features.add(feature_id)
                
                # Read and parse the HTML file
                try:
                    with open(report_info['fullPath'], 'r', encoding='utf-8') as f:
                        html_content = f.read()
                    
                    result = parse_cucumber_report_html(html_content, feature_id)
                    if result:
                        # Store individual feature details
                        feature_details.append({
                            'feature_name': result['feature_name'],
                            'scenarios': result['total_scenarios'],
                            'passed': result['passed_scenarios'],
                            'failed': result['failed_scenarios'],
                            'status': result['status']
                        })
                        
                        # Aggregate totals
                        total_scenarios += result['total_scenarios']
                        passed_scenarios += result['passed_scenarios']
                        failed_scenarios += result['failed_scenarios']
                        
                        total_features += result['total_features']
                        passed_features += result['passed_features']
                        failed_features += result['failed_features']
                        
                        total_steps += result['total_steps']
                        passed_steps += result['passed_steps']
                        failed_steps += result['failed_steps']
                        skipped_steps += result['skipped_steps']
                        
                        total_duration_ms += result['duration_ms']
                        
                except Exception as e:
                    print(f"Error parsing {feature_id}: {e}")
                    continue
            
            # Calculate pass rates
            scenario_pass_rate = (passed_scenarios / total_scenarios * 100) if total_scenarios > 0 else 0
            feature_pass_rate = (passed_features / total_features * 100) if total_features > 0 else 0
            step_pass_rate = (passed_steps / total_steps * 100) if total_steps > 0 else 0
            
            print(f"✅ Real Jenkins archive data: {total_scenarios} scenarios ({passed_scenarios} passed, {failed_scenarios} failed)")
            
            return {
                'total_scenarios': total_scenarios,
                'passed_scenarios': passed_scenarios,
                'failed_scenarios': failed_scenarios,
                'scenario_pass_rate': round(scenario_pass_rate, 1),
                'total_features': total_features,
                'passed_features': passed_features,
                'failed_features': failed_features,
                'feature_pass_rate': round(feature_pass_rate, 1),
                'total_steps': total_steps,
                'passed_steps': passed_steps,
                'failed_steps': failed_steps,
                'skipped_steps': skipped_steps,
                'step_pass_rate': round(step_pass_rate, 1),
                'duration': total_duration_ms,
                'source': 'real_jenkins_archive',
                'feature_details': feature_details
            }
            
        finally:
            # Always clean up temporary directory
            if temp_dir and os.path.exists(temp_dir):
                shutil.rmtree(temp_dir, ignore_errors=True)
        
    except Exception as e:
        print(f"Error getting cucumber data from archive for build {build_number}: {e}")
        return None


def get_real_test_results(build_info, job_name, auth=None):
    """
    Get real test results by downloading complete Jenkins build archive.
    This works for all builds: successful, failed, or manually terminated.
    """
    if not build_info or 'number' not in build_info:
        return None
    
    build_number = build_info['number']
    build_result = build_info.get('result', 'UNKNOWN')
    build_url = build_info.get('url', '')
    
    # Get Jenkins auth from config if not provided
    if not auth:
        from src.config import DashboardConfig
        config = DashboardConfig()
        auth = (config.JENKINS_USER, config.JENKINS_TOKEN)
    
    print(f"🔄 Getting real-time data for build {build_number} ({build_result})...")
    
    # Try to get real cucumber data from complete build archive
    cucumber_data = get_real_cucumber_data_from_archive(build_url, build_number, auth)
    
    if cucumber_data:
        # Add build-specific information
        cucumber_data.update({
            'build_number': build_number,
            'build_url': build_url,
            'build_result': build_result,
            'timestamp': build_info.get('timestamp'),
        })
        
        print(f"✅ Real-time data for build {build_number}: {cucumber_data['total_scenarios']} scenarios")
        return cucumber_data
    
    # Even if no cucumber reports, show that we tried to get real data
    print(f"⚠️ No cucumber reports found in build {build_number} archive - build may have failed early")
    
    # For builds that failed early (syntax errors, etc.), show minimal real data
    return {
        'build_number': build_number,
        'build_url': build_url,  
        'build_result': build_result,
        'total_scenarios': 0,
        'passed_scenarios': 0,
        'failed_scenarios': 0,
        'scenario_pass_rate': 0.0,
        'total_features': 0,
        'passed_features': 0,
        'failed_features': 0,
        'feature_pass_rate': 0.0,
        'total_steps': 0,
        'passed_steps': 0,
        'failed_steps': 0,
        'skipped_steps': 0,
        'step_pass_rate': 0.0,
        'timestamp': build_info.get('timestamp'),
        'duration': build_info.get('duration', 0),
        'source': 'real_jenkins_failed_build',
        'feature_details': [],
        'error_message': f'Build {build_number} failed early - no test reports generated'
    }


def get_jenkins_crumb(base_url, auth):
    """
    Get Jenkins CSRF crumb headers if CSRF protection is enabled.
    Returns a dict of headers to include in POST requests or empty dict if not required.
    """
    try:
        crumb_url = f"{base_url.rstrip('/')}/crumbIssuer/api/json"
        response = requests.get(crumb_url, auth=auth, timeout=20)
        if response.status_code == 404:
            return {}
        response.raise_for_status()
        data = response.json()
        header_name = data.get("crumbRequestField", "Jenkins-Crumb")
        header_value = data.get("crumb")
        if header_name and header_value:
            return {header_name: header_value}
        return {}
    except Exception as e:
        print(f"Warning: Could not obtain Jenkins crumb: {e}")
        return {}


def trigger_build(job_url, auth, crumb_headers=None):
    """
    Trigger a Jenkins job build. Returns True if the request was accepted.
    """
    try:
        build_endpoint = f"{job_url.rstrip('/')}/build"
        headers = {}
        if crumb_headers:
            headers.update(crumb_headers)
        response = requests.post(build_endpoint, auth=auth, headers=headers, timeout=30)
        # Jenkins typically returns 201 Created or 302 redirect to queue item
        if response.status_code in (200, 201, 202, 302):
            return True
        print(f"Failed to trigger build for {job_url}: {response.status_code} {response.text}")
        return False
    except Exception as e:
        print(f"Error triggering build for {job_url}: {e}")
        return False


def trigger_builds_by_substring(df, substring, base_url=None, auth=None):
    """
    Convenience helper to trigger all jobs whose name contains a substring (case-insensitive).
    Returns (num_triggered, failed_names)
    """
    if auth is None:
        # Build auth from config if not provided
        auth = HTTPBasicAuth(DashboardConfig.JENKINS_USER, DashboardConfig.JENKINS_TOKEN)
    if base_url is None:
        base_url = DashboardConfig.JENKINS_BASE_URL

    try:
        target_jobs = df[df["name"].str.contains(substring, case=False, na=False)]
    except Exception:
        target_jobs = df.iloc[0:0]

    if target_jobs.empty:
        return 0, []

    crumb_headers = get_jenkins_crumb(base_url, auth)
    successes = 0
    failures = []
    for _, row in target_jobs.iterrows():
        ok = trigger_build(row.get("url", ""), auth, crumb_headers)
        if ok:
            successes += 1
        else:
            failures.append(row.get("name", "unknown"))
    return successes, failures

def generate_mock_test_results(build_info, job_name):
    """
    Generate mock test results data (fallback when no real reports are found).
    """
    if not build_info or 'number' not in build_info:
        return None
    
    build_number = build_info['number']
    build_result = build_info.get('result', 'UNKNOWN')
    build_url = build_info.get('url', '')
    
    # Set random seed based on build number for consistent results
    random.seed(build_number + hash(job_name))
    
    # Generate realistic test data based on build status
    if build_result == 'SUCCESS':
        total_scenarios = random.randint(15, 30)
        passed_scenarios = random.randint(int(total_scenarios * 0.8), total_scenarios)
        failed_scenarios = total_scenarios - passed_scenarios
        
        total_features = random.randint(3, 8)
        passed_features = random.randint(int(total_features * 0.7), total_features)
        failed_features = total_features - passed_features
        
    elif build_result == 'FAILURE':
        total_scenarios = random.randint(10, 25)
        failed_scenarios = random.randint(int(total_scenarios * 0.3), int(total_scenarios * 0.8))
        passed_scenarios = total_scenarios - failed_scenarios
        
        total_features = random.randint(2, 6)
        failed_features = random.randint(1, total_features)
        passed_features = total_features - failed_features
        
    elif build_result == 'UNSTABLE':
        total_scenarios = random.randint(12, 28)
        failed_scenarios = random.randint(int(total_scenarios * 0.2), int(total_scenarios * 0.5))
        passed_scenarios = total_scenarios - failed_scenarios
        
        total_features = random.randint(3, 7)
        failed_features = random.randint(1, int(total_features * 0.6))
        passed_features = total_features - failed_features
        
    else:
        return None
    
    # Calculate additional metrics
    scenario_pass_rate = (passed_scenarios / total_scenarios * 100) if total_scenarios > 0 else 0
    feature_pass_rate = (passed_features / total_features * 100) if total_features > 0 else 0
    
    # Generate step-level data
    total_steps = random.randint(total_scenarios * 3, total_scenarios * 8)
    failed_steps = failed_scenarios * random.randint(1, 3)
    passed_steps = total_steps - failed_steps
    step_pass_rate = (passed_steps / total_steps * 100) if total_steps > 0 else 0
    
    return {
        'build_number': build_number,
        'build_url': build_url,
        'build_result': build_result,
        'total_scenarios': total_scenarios,
        'passed_scenarios': passed_scenarios,
        'failed_scenarios': failed_scenarios,
        'scenario_pass_rate': round(scenario_pass_rate, 1),
        'total_features': total_features,
        'passed_features': passed_features,
        'failed_features': failed_features,
        'feature_pass_rate': round(feature_pass_rate, 1),
        'total_steps': total_steps,
        'passed_steps': passed_steps,
        'failed_steps': failed_steps,
        'skipped_steps': 0,
        'step_pass_rate': round(step_pass_rate, 1),
        'timestamp': build_info.get('timestamp'),
        'duration': build_info.get('duration', 0),
        'source': 'mock_data'
    }


@st.cache_data(show_spinner=False)
def get_all_jenkins_items(url, _auth):
    items = []
    # Enhanced API call to get more detailed information including build duration and build history
    api_url = (
        f"{url.rstrip('/')}/api/json?tree=jobs[name,url,description,_class,lastBuild[result,url,timestamp,duration,number],"
        f"lastSuccessfulBuild[timestamp,duration,number],lastFailedBuild[timestamp,duration,number],"
        f"builds[timestamp,result,duration,number,url]{{0,50}},property[parameterDefinitions[name,defaultParameterValue[value]]],buildable,color]"
    )
    try:
        response = requests.get(api_url, auth=_auth)
        response.raise_for_status()
        data = response.json()
        for job in data.get("jobs", []):
            job_url = job.get("url")
            job_class = job.get("_class")
            job_description = job.get("description", "") or ""
            if "folder" in job_class.lower():
                items.extend(get_all_jenkins_items(job_url, _auth))
            else:
                last_build = job.get("lastBuild")
                last_successful = job.get("lastSuccessfulBuild")
                last_failed = job.get("lastFailedBuild")
                builds = job.get("builds", [])
                
                # Determine if job is disabled (not buildable)
                is_disabled = not job.get("buildable", True)
                
                # Get last build info
                if last_build:
                    status = last_build.get("result")
                    if status is None:
                        status = "IN_PROGRESS"
                    build_url = last_build.get("url")
                    last_build_timestamp = last_build.get("timestamp")
                    last_build_duration = last_build.get("duration", 0)  # Duration in milliseconds
                    last_build_date = None
                    if last_build_timestamp:
                        last_build_date = datetime.fromtimestamp(last_build_timestamp/1000, tz=timezone.utc)
                else:
                    status = "Not Built"
                    build_url = ""
                    last_build_date = None
                    last_build_duration = 0
                
                # Get last successful build info
                last_successful_date = None
                last_successful_duration = 0
                if last_successful and last_successful.get("timestamp"):
                    last_successful_date = datetime.fromtimestamp(last_successful.get("timestamp")/1000, tz=timezone.utc)
                    last_successful_duration = last_successful.get("duration", 0)
                
                # Get last failed build info
                last_failed_date = None
                last_failed_duration = 0
                if last_failed and last_failed.get("timestamp"):
                    last_failed_date = datetime.fromtimestamp(last_failed.get("timestamp")/1000, tz=timezone.utc)
                    last_failed_duration = last_failed.get("duration", 0)
                
                # Calculate days since last build
                days_since_last_build = None
                if last_build_date:
                    days_since_last_build = (datetime.now(timezone.utc) - last_build_date).days
                
                # Get total build count and calculate success rate
                total_builds = len(builds) if builds else 0
                
                # Calculate success/failure rates and duration statistics from build history
                success_count = 0
                failure_count = 0
                success_rate = 0.0
                build_durations = []
                successful_durations = []
                failed_durations = []
                
                if builds:
                    for build in builds:
                        build_result = build.get("result")
                        build_duration = build.get("duration", 0)
                        
                        if build_duration > 0:  # Only include builds with valid duration
                            build_durations.append(build_duration)
                            
                            if build_result == "SUCCESS":
                                success_count += 1
                                successful_durations.append(build_duration)
                            elif build_result in ["FAILURE", "UNSTABLE", "ABORTED"]:
                                failure_count += 1
                                failed_durations.append(build_duration)
                    
                    # Calculate success rate (only if there are builds)
                    if total_builds > 0:
                        success_rate = (success_count / total_builds) * 100
                
                # Calculate duration statistics
                avg_build_duration = sum(build_durations) / len(build_durations) if build_durations else 0
                avg_successful_duration = sum(successful_durations) / len(successful_durations) if successful_durations else 0
                avg_failed_duration = sum(failed_durations) / len(failed_durations) if failed_durations else 0
                min_build_duration = min(build_durations) if build_durations else 0
                max_build_duration = max(build_durations) if build_durations else 0
                
                # Use simple test job detection with exclusion list
                job_name = job.get("name", "")
                is_test_job_result = is_test_job(job_name)
                
                # Generate build-wise test results only for pipelines whose description contains required metadata
                build_test_results = []
                def is_qa_pipeline_description(text: str) -> bool:
                    if not text:
                        return False
                    # Normalize description: strip HTML tags and collapse whitespace
                    try:
                        norm = re.sub(r"<[^>]+>", " ", str(text))
                        norm = re.sub(r"\s+", " ", norm).strip().lower()
                    except Exception:
                        norm = str(text).lower()
                    # Include if ANY of these markers appears
                    patterns_any = [
                        r"\bowner_name\s*:\s*qe\b",
                        r"\bowner_email\s*:\s*qe@digite\.com\b",
                        r"\bdescription\s*:\s*this pipeline used for qe common app deployment\b",
                        r"\bother_tag\s*:\s*selenium\b",
                        r"\btags\s*:\s*selenium-run\b",
                    ]
                    return any(re.search(p, norm, flags=re.IGNORECASE) for p in patterns_any)

                if is_qa_pipeline_description(job_description):
                    for build in builds:
                        build_number = build.get('number')
                        print(f"🎯 Processing QA-tagged pipeline build {build_number}")
                        test_result = get_real_test_results(build, job_name, _auth)
                        if test_result:
                            build_test_results.append(test_result)

                items.append(
                    {
                        "name": job_name,
                        "url": job_url,
                        "description": job_description,
                        "type": job_class,
                        "last_build_status": status,
                        "last_build_url": build_url if build_url else "",
                        "folder": extract_folder_from_url(job_url),
                        "is_disabled": is_disabled,
                        "last_build_date": last_build_date,
                        "last_successful_date": last_successful_date,
                        "last_failed_date": last_failed_date,
                        "days_since_last_build": days_since_last_build,
                        "total_builds": total_builds,
                        "success_count": success_count,
                        "failure_count": failure_count,
                        "success_rate": success_rate,
                        "is_test_job": is_test_job_result,
                        # Duration data
                        "last_build_duration": last_build_duration,
                        "last_successful_duration": last_successful_duration,
                        "last_failed_duration": last_failed_duration,
                        "avg_build_duration": avg_build_duration,
                        "avg_successful_duration": avg_successful_duration,
                        "avg_failed_duration": avg_failed_duration,
                        "min_build_duration": min_build_duration,
                        "max_build_duration": max_build_duration,
                        "total_build_duration": sum(build_durations) if build_durations else 0,
                        # Test results data for QA pipelines
                        "build_test_results": build_test_results,
                    }
                )
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching data from {api_url}: {e}")
    return items
