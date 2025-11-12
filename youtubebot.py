# -*- coding: utf-8 -*-

import requests
import time
import random
import sys 
import threading 
from concurrent.futures import ThreadPoolExecutor
import signal 
from collections import Counter 
import base64 
import urllib3 # YENİ İMPORT

# Disable SSL warnings using the standard urllib3 way
from urllib3.exceptions import InsecureRequestWarning # UYARI SINIFI STANDART YERİNDEN ÇEKİLDİ
urllib3.disable_warnings(InsecureRequestWarning) # UYARILAR DİREKT URLLIB3 ÜZERİNDEN DEVRE DIŞI BIRAKILDI

# --- GLOBAL CONTROL FLAGS ---
STOP_FLAG = threading.Event()
DELAY_PER_LOOP_ITERATION = 0.1 

# --- KEEP-ALIVE SETTING ---
MIN_KEEP_ALIVE_SECONDS = 20.0 # Minimum duration for a successful connection

# --- LOGGING & REPORTING ---
# Stores all errors: [(error_type, proxy), ...]
ERROR_LOG = []
ERROR_LOG_LOCK = threading.Lock() 

# --- BYPASS SETTINGS ---
REFERER_LIST = [
    'https://www.google.com/', 
    'https://www.bing.com/',
    'https://t.co/', 
    'https://www.reddit.com/',
    'https://duckduckgo.com/',
    None 
]
TIMEOUT_MIN = 15.0
TIMEOUT_MAX = 25.0

# --- QUARANTINE SETTINGS ---
QUARANTINE_DURATION_SECONDS = 60 
QUARANTINE_MAP = {}
QUARANTINE_COUNT_MAP = {}
QUARANTINE_LOCK = threading.Lock()

# REPORTING SETTINGS
REPORT_WAIT_SECONDS = 10 
MIN_QUARANTINE_COUNT = 2 

# --- USER-AGENT LIST ---
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Linux; Android 10; SM-G960F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (Linux; Android 13; Pixel 6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/119.0.6045.169 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/119.0.6045.169 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Android 13; Mobile; rv:120.0) Gecko/120.0 Firefox/120.0',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 OPR/106.0.0.0'
]

# PROXY CREDENTIALS
PROXY_USER = "bunpajoq"
PROXY_PASS = "kp93spq7gp98"
AUTH_STRING = f"{PROXY_USER}:{PROXY_PASS}@"

# --- PROXY LISTS (Same as before) ---
NEW_AUTH_PROXIES = [
    f"http://{AUTH_STRING}142.111.48.253:7030",
    f"http://{AUTH_STRING}31.59.20.176:6754",
    f"http://{AUTH_STRING}23.95.150.145:6114",
    f"http://{AUTH_STRING}198.23.239.134:6540",
    f"http://{AUTH_STRING}45.38.107.97:6014",
    f"http://{AUTH_STRING}107.172.163.27:6543",
    f"http://{AUTH_STRING}64.137.96.74:6641",
    f"http://{AUTH_STRING}216.10.27.159:6837",
    f"http://{AUTH_STRING}142.111.67.146:5611",
    f"http://{AUTH_STRING}142.147.128.93:6593"
]

HTTP_PROXY_LIST = [
    "211.230.49.122:3128",
    "41.223.119.156:3128",
    "185.191.236.162:3128" 
]

SOCKS5_PROXY_LIST = [
    "socks5://121.169.46.116:1090", 
    "socks5://132.148.82.125:45605", 
    "socks5://98.188.47.150:4145",
    "socks5://98.191.0.47:4145",
    "socks5://98.190.239.3:4145",
    "socks5://98.182.171.16:4145",
    "socks5://98.178.72.21:10919",
    "socks5://98.175.31.222:4145",
    "socks5://98.181.137.80:4145",
    "socks5://98.170.57.23:4145",
    "socks5://94.233.120.19:1080",
    "socks5://94.74.80.88:9090",
    "socks5://81.143.236.200:443",
    "socks5://85.172.55.85:1080",
    "socks5://91.214.62.121:8053",
    "socks5://8.222.152.163:1100",
    "socks5://82.200.235.134:18508",
    "socks5://8.212.151.166:51",
    "socks5://8.222.214.90:33333",
    "socks5://8.219.234.213:1011",
    "socks5://89.46.249.253:9876", 
    "socks5://8.219.60.170:1111",
    "socks5://8.222.152.163:1111",
    "socks5://8.218.99.137:1011",
    "socks5://8.215.47.191:10080",
    "socks5://8.219.59.182:1111", 
    "socks5://8.219.5.240:8009",
    "socks5://8.213.222.247:1080",
    "socks5://8.213.222.247:8080",
    "socks5://8.218.227.50:1011",
    "socks5://8.219.236.16:1145",
    "socks5://8.213.222.247:9098",
]

PROXY_LIST = NEW_AUTH_PROXIES + HTTP_PROXY_LIST + SOCKS5_PROXY_LIST
PROXY_COUNT = len(PROXY_LIST)

# GLOBAL COUNTER
connection_counter_lock = threading.Lock()
connection_counter = 0

# --- HELPER AND SIGNAL FUNCTIONS ---

def generate_visitor_cookie():
    """Generates a random, base64-encoded string, mimicking a YouTube VISITOR_INFO1_LIVE cookie."""
    # Creates a random 11-byte sequence and base64 encodes it (a common pattern for this cookie)
    random_bytes = bytes([random.randint(0, 255) for _ in range(11)])
    # The result needs to be cleaned to remove padding characters (=) which YouTube usually omits
    return base64.b64encode(random_bytes).decode().rstrip('=')


def input_listener():
    """Waits for user input 's' to set the STOP_FLAG."""
    global STOP_FLAG
    print("\n[CONTROL] Press **'s'** and ENTER to stop the program (or use CTRL+C).")
    try:
        while not STOP_FLAG.is_set():
            try:
                user_input = input().strip().lower()
                if user_input == 's':
                    print("\n[CONTROL] 's' input detected. Waiting for running connections to finish...")
                    STOP_FLAG.set()
                    break
            except EOFError:
                STOP_FLAG.set()
                break
            except Exception:
                time.sleep(0.1)
                
    except Exception as e:
        STOP_FLAG.set()

def print_error_summary():
    """Processes the ERROR_LOG and prints a summary of unique error types."""
    global ERROR_LOG
    global ERROR_LOG_LOCK
    
    print("\n-----------------------------------------------------------------------------------------------------")
    print("📋 **ERROR TYPE SUMMARY REPORT** 📋")
    print("-----------------------------------------------------------------------------------------------------")
    
    with ERROR_LOG_LOCK:
        if not ERROR_LOG:
            print("✅ No connection errors were logged during this session.")
            return

        # 1. Count occurrences of each error type
        error_types = [error_type for error_type, proxy in ERROR_LOG]
        error_counts = Counter(error_types)
        
        # 2. Get unique error list for display
        unique_errors = sorted(error_counts.items(), key=lambda item: item[1], reverse=True)
        
        print(f"Total Errors Logged: {len(ERROR_LOG)}\n")
        print("Breakdown by Error Type (Count | Type):")
        print("---------------------------------------")
        
        for error_type, count in unique_errors:
            print(f"| {count: <5} | {error_type}")
        
    print("-----------------------------------------------------------------------------------------------------")


def quarantine_report_and_exit(results_list=None):
    """Waits for a short period, reports quarantined proxies, and prints error summary."""
    global QUARANTINE_COUNT_MAP
    global AUTH_STRING
    global REPORT_WAIT_SECONDS
    global MIN_QUARANTINE_COUNT
    
    print(f"\n[REPORT] Waiting for **{REPORT_WAIT_SECONDS} seconds** for remaining connections to finish...")
    time.sleep(REPORT_WAIT_SECONDS)
    
    # 1. Quarantined Proxy Report
    def clean_proxy_display(proxy):
        return proxy.replace("socks5://", "").replace(f"http://{AUTH_STRING}", "")
    
    print("\n-----------------------------------------------------------------------------------------------------")
    print(f"🚨🚨 **PERMANENTLY FAILING PROXY REPORT (Quarantine Count >= {MIN_QUARANTINE_COUNT})** 🚨🚨")
    print("-----------------------------------------------------------------------------------------------------")
    
    found_bad_proxies = False
    with QUARANTINE_LOCK:
        for proxy, count in QUARANTINE_COUNT_MAP.items():
            if count >= MIN_QUARANTINE_COUNT:
                found_bad_proxies = True
                print(f"❌ {clean_proxy_display(proxy)}: Quarantined {count} times.")

    if not found_bad_proxies:
        print("✅ No permanently failing proxies (quarantined at least twice) found in this session.")
        
    print("-----------------------------------------------------------------------------------------------------")
    
    # 2. Error Summary (NEW)
    print_error_summary()
    
    if results_list is None: 
        sys.exit(0)
    
def signal_handler(sig, frame):
    """Handles CTRL+C (SIGINT) to stop the process gracefully and report."""
    print("\n[CONTROL] CTRL+C detected. Waiting for running connections to finish...")
    STOP_FLAG.set()
    quarantine_report_and_exit() 

# --- CORE FUNCTION: visit_website (Guest Cookie Logic Added) ---

def visit_website(url, proxy, conn_id):
    """
    Connects to the specified URL and keeps the connection alive (streaming) for at least 20 seconds.
    Includes a random VISITOR_INFO1_LIVE cookie to simulate a unique guest user.
    """
    
    global connection_counter
    global TIMEOUT_MIN, TIMEOUT_MAX 
    global ERROR_LOG, ERROR_LOG_LOCK
    global MIN_KEEP_ALIVE_SECONDS
    
    s = requests.Session()
    proxies = {}
    
    # 1. Prepare Headers (User-Agent & Referer)
    headers = {'User-Agent': random.choice(USER_AGENTS)}
    random_referer = random.choice(REFERER_LIST)
    if random_referer:
        headers['Referer'] = random_referer
        
    dynamic_timeout = random.uniform(TIMEOUT_MIN, TIMEOUT_MAX)
    
    # 2. Prepare Guest Cookie
    guest_cookie_value = generate_visitor_cookie()
    # Add the initial guest cookie to the session (will be sent on the first request)
    s.cookies.set('VISITOR_INFO1_LIVE', guest_cookie_value, domain='.youtube.com') 
    
    # 3. Proxy Setup
    if proxy:
        if proxy.startswith("socks5://"):
            proxies = {"http": proxy, "https": proxy}
            protocol = "SOCKS5"
        elif proxy.startswith("http://"):
            proxies = {"http": proxy, "https": proxy}
            protocol = "AUTH/HTTP/S"
        else:
            http_proxy_url = f"http://{proxy}"
            proxies = {"http": http_proxy_url, "https": http_proxy_url}
            protocol = "HTTP/S"
            
        proxy_display = proxy.replace("socks5://", "").replace(f"http://{AUTH_STRING}", "")
    else:
        proxy_display = "NO PROXY (Direct)"
        protocol = "Direct"

    with connection_counter_lock:
        connection_counter += 1
        current_count = connection_counter
        
    print(f"[{current_count:05d} | {protocol}] START: Proxy={proxy_display} | TO={dynamic_timeout:.1f}s | Ref={random_referer if random_referer else 'None'}") 
    
    # Helper function to handle proxy status (success/quarantine) and log errors
    def handle_proxy_status(is_success, proxy, error_type=None):
        if not is_success and error_type:
            with ERROR_LOG_LOCK:
                ERROR_LOG.append((error_type, proxy)) 
            
        with QUARANTINE_LOCK:
            if is_success:
                if proxy in QUARANTINE_MAP:
                    del QUARANTINE_MAP[proxy]
                return f"SUCCESS:{proxy}"
            else:
                QUARANTINE_MAP[proxy] = time.time() + QUARANTINE_DURATION_SECONDS
                QUARANTINE_COUNT_MAP[proxy] = QUARANTINE_COUNT_MAP.get(proxy, 0) + 1 
                proxy_display_clean = proxy.replace("socks5://", "").replace(f"http://{AUTH_STRING}", "")
                print(f"[QUARANTINE] Failing proxy quarantined: {proxy_display_clean}. Duration: {QUARANTINE_DURATION_SECONDS}s. Total failures: {QUARANTINE_COUNT_MAP[proxy]}")
                
                if error_type:
                    return f"ERROR:{proxy}:{error_type}"
                else:
                    return f"ERROR:{proxy}"

    try:
        start_time = time.time()
        
        # Send the GET request
        response = s.get(url, proxies=proxies, timeout=dynamic_timeout, verify=False, headers=headers, stream=True) 
        
        if response.status_code == 200:
            elapsed_initial = time.time() - start_time
            
            print(f"[{current_count:05d}] **SUCCESS 200 (Keep-Alive)**: Proxy={proxy_display} | Initial Conn Time={elapsed_initial:.2f}s | Guest Cookie Sent")
            
            # --- Keep-Alive Data Streaming Loop ---
            bytes_received = 0
            try:
                # Iterate content to simulate streaming and keep connection alive
                for chunk in response.iter_content(chunk_size=1024): 
                    if STOP_FLAG.is_set():
                        break
                    bytes_received += len(chunk)
                    pass 
                
            except Exception as e:
                error_type = type(e).__name__
                # Log this as a failure, but proceed to check minimum duration
                print(f"[{current_count:05d}] KEEP-ALIVE INTERRUPTED ({error_type}): Proxy={proxy_display}")

            finally:
                current_duration = time.time() - start_time
                
                # --- MINIMUM DURATION CHECK ---
                time_to_wait = 0
                if current_duration < MIN_KEEP_ALIVE_SECONDS:
                    time_to_wait = MIN_KEEP_ALIVE_SECONDS - current_duration
                    print(f"[{current_count:05d}] INFO: Duration {current_duration:.2f}s < Minimum {MIN_KEEP_ALIVE_SECONDS}s. Sleeping for {time_to_wait:.2f}s...")
                    time.sleep(time_to_wait)
                # ----------------------------------------
                
                final_time = time.time() - start_time
                
                response.close()
                
                if 'error_type' in locals():
                    # If an exception interrupted streaming, report as failure
                    print(f"[{current_count:05d}] KEEP-ALIVE ENDED (Interrupted): Proxy={proxy_display} | Total Duration={final_time:.2f}s")
                    return handle_proxy_status(False, proxy, error_type)
                else:
                    # If streaming completed or was stopped by STOP_FLAG, report as success
                    print(f"[{current_count:05d}] KEEP-ALIVE ENDED (Success): Proxy={proxy_display} | Total Duration={final_time:.2f}s | Data Received={bytes_received/1024:.2f} KB")
                    return handle_proxy_status(True, proxy) 

        else:
            error_code = f"CODE {response.status_code}"
            print(f"[{current_count:05d}] ERROR CODE {response.status_code}: Proxy={proxy_display} | Status={response.status_code}")
            return handle_proxy_status(False, proxy, error_code) 
            
    except requests.exceptions.ProxyError as e:
        error_type = "PROXY_FATAL"
        print(f"[{current_count:05d}] FATAL PROXY ERROR: Proxy={proxy_display} ({protocol} Connection Issue)")
        return handle_proxy_status(False, proxy, error_type)
    
    except requests.exceptions.Timeout:
        error_type = "TIMEOUT"
        print(f"[{current_count:05d}] TIMEOUT ERROR: Proxy={proxy_display} (Initial Connection Timeout - TO: {dynamic_timeout:.1f}s)")
        return handle_proxy_status(False, proxy, error_type) 
        
    except requests.exceptions.RequestException as e:
        error_type = type(e).__name__
        print(f"[{current_count:05d}] REQUEST EXCEPTION ({error_type}): Proxy={proxy_display}")
        return handle_proxy_status(False, proxy, error_type) 
        
    except Exception as e:
        error_type = "UNEXPECTED"
        print(f"[{current_count:05d}] UNEXPECTED ERROR: Proxy={proxy_display} | Error={str(e)}")
        return handle_proxy_status(False, proxy, error_type)


# --- main() Block ---

def main():
    """Main program flow."""
    global STOP_FLAG
    global PROXY_LIST
    global PROXY_COUNT
    global DELAY_PER_LOOP_ITERATION 
    global TIMEOUT_MIN, TIMEOUT_MAX 
    global MIN_KEEP_ALIVE_SECONDS

    # 1. Thread count
    while True:
        try:
            max_workers = int(input("How many MAXIMUM SIMULTANEOUS connections (threads) should run? (Recommended: 1 - 50): "))
            if max_workers > 0:
                if max_workers > 50:
                    print("Warning: Too high thread count (more than 50) may seriously affect system performance.")
                break
            else:
                print("Please enter a positive number.")
        except ValueError:
            print("Invalid input. Please enter a number.")
            
    # 2. TIMEOUT RANGE (User input)
    while True:
        try:
            min_timeout_input = input("1. Question: Random Timeout **start** seconds? (e.g: 15): ")
            temp_min = float(min_timeout_input)
            
            max_timeout_input = input("2. Question: Random Timeout **end** seconds? (e.g: 25): ")
            temp_max = float(max_timeout_input)
            
            if temp_min > 0 and temp_max > temp_min:
                TIMEOUT_MIN = temp_min
                TIMEOUT_MAX = temp_max
                break
            else:
                print("Error: Start must be greater than zero and End must be greater than Start.")
        except ValueError:
            print("Invalid input. Please enter a number.")
            
    # 3. Target URL
    target_url = input("Enter the Target URL (e.g: https://www.youtube.com/shorts/...): ")
    

    if not PROXY_LIST:
        print("\nProxy list is empty. All connections will use your own IP.")
        
    print("\n-----------------------------------------------------------------------------------------------------")
    print(f"OPERATION STARTED: Max {max_workers} concurrent connections.")
    print(f"**MINIMUM SUCCESSFUL CONNECTION DURATION: {MIN_KEEP_ALIVE_SECONDS} seconds**")
    print(f"**COOKIE SIMULATION: Unique Guest ID (VISITOR_INFO1_LIVE)**")
    print(f"**LOOP DELAY (TO PREVENT CPU SPIKES): {DELAY_PER_LOOP_ITERATION} seconds**") 
    print(f"**QUARANTINE DURATION ON FAILURE: {QUARANTINE_DURATION_SECONDS} seconds**")
    print(f"**DYNAMIC TIMEOUT RANGE: {TIMEOUT_MIN:.1f} - {TIMEOUT_MAX:.1f} seconds**")
    print(f"Total Initial Proxy Count: {PROXY_COUNT}")
    print("!!! CONNECTIONS WILL BE KEPT ALIVE UNTIL YOU PRESS 's'. !!!")
    print(f"Target URL: {target_url}")
    print("-----------------------------------------------------------------------------------------------------")
    
    
    proxy_index = 0
    listener_thread = threading.Thread(target=input_listener, daemon=True)
    listener_thread.start()
    
    signal.signal(signal.SIGINT, signal_handler)

    all_results = [] 

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        
        futures = []
        
        while not STOP_FLAG.is_set():
            
            # --- 1. CLEAN PROXIES THAT CAME OUT OF QUARANTINE (REHABILITATE) ---
            with QUARANTINE_LOCK:
                current_time = time.time()
                keys_to_remove = [proxy for proxy, exit_time in QUARANTINE_MAP.items() if current_time > exit_time]
                for proxy in keys_to_remove:
                    del QUARANTINE_MAP[proxy]
                    print(f"[QUARANTINE] Proxy exited quarantine and will be retried: {proxy.replace(f'http://{AUTH_STRING}', '').replace('socks5://', '')}")

            # --- 2. ATTEMPT A NEW CONNECTION ---
            if len(futures) < max_workers and PROXY_COUNT > 0:
                
                current_proxy = None
                start_index = proxy_index
                
                while True:
                    temp_proxy = PROXY_LIST[proxy_index % PROXY_COUNT]
                    proxy_index += 1
                    
                    with QUARANTINE_LOCK:
                        is_quarantined = temp_proxy in QUARANTINE_MAP
                    
                    if not is_quarantined:
                        current_proxy = temp_proxy
                        break
                    
                    if proxy_index % PROXY_COUNT == start_index % PROXY_COUNT:
                        break 
                
                if current_proxy is not None:
                    future = executor.submit(visit_website, target_url, current_proxy, 0) 
                    futures.append(future)
                elif len(QUARANTINE_MAP) == PROXY_COUNT:
                    pass 

            # --- 3. PROCESS FINISHED CONNECTION RESULTS ---
            for future in list(futures):
                if future.done():
                    result = future.result()
                    all_results.append(result)
                    futures.remove(future)

            if not STOP_FLAG.is_set():
                time.sleep(DELAY_PER_LOOP_ITERATION)
            
        print(f"\n[CONTROL] Stop signal received. Finishing the remaining {len(futures)} connections...")
        
        # Wait for all futures to complete after STOP_FLAG is set
        for future in futures:
            result = future.result()
            all_results.append(result)
            
    # Final report and exit
    quarantine_report_and_exit(results_list=all_results)
    
    return all_results

if __name__ == "__main__":
    print("WARNING: This tool will send traffic to a website. Please use it only on your own site or in an environment where you have permission.")
    print("------------------------------------------------------------------------------------------------------------------------")
    print(f"Initial Proxy Count: {PROXY_COUNT}. The program runs continuously until you press **'s'**.")
    
    time.sleep(1) 
    
    results_list = main()
    
    # --- PROXY RESULT REPORTING AFTER main() --- 
    
    print(f"\n-----------------------------------------------------------------------------------------------------")
    print(f"**TOTAL CONNECTION ATTEMPTS (Until Program Stop): {connection_counter}**")
    print(f"-----------------------------------------------------------------------------------------------------")

    successful_proxies = set() 
    for result in results_list:
        if result.startswith("SUCCESS"):
            proxy = result.split(':', 1)[1] 
            successful_proxies.add(proxy)
    
    print("\n--- TEST RESULTS SUMMARY ---")
    print(f"Total Initial Proxy Count: {PROXY_COUNT}")
    print(f"Number of unique connections that were successful at least once in this session: {len(successful_proxies)}")
    print(f"Proxies Preserved for the next run (Original List Kept): {PROXY_COUNT}") 


    print("\n--- CLEAN AUTHENTICATED HTTP/S LIST FOR COPYING (ORIGINAL) ---")
    print(f"# Format: http://{PROXY_USER}:{PROXY_PASS}@ip:port")
    print("NEW_AUTH_PROXIES = [")
    for i, proxy in enumerate(NEW_AUTH_PROXIES): 
        print(f'    "{proxy}"{"," if i < len(NEW_AUTH_PROXIES) - 1 else ""}')
    print("]")

    print("\n--- CLEAN STANDARD HTTP/S LIST FOR COPYING (ORIGINAL) ---")
    print("HTTP_PROXY_LIST = [")
    for i, proxy in enumerate(HTTP_PROXY_LIST):
        print(f'    "{proxy}"{"," if i < len(HTTP_PROXY_LIST) - 1 else ""}')
    print("]")

    print("\n--- CLEAN SOCKS5 LIST FOR COPYING (ORIGINAL) ---")
    print("SOCKS5_PROXY_LIST = [")
    for i, proxy in enumerate(SOCKS5_PROXY_LIST):
        print(f'    "{proxy}"{"," if i < len(SOCKS5_PROXY_LIST) - 1 else ""}')
    print("]")

    print("\nProgram finished.")
