import time
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from .dns_resolver import resolve_domain
from .ping_tester import ping_test
from .result_logger import log_results_after_domain_check


def countdown_timer(seconds, logger):
    """
    显示倒数计时器和进度条
    
    Args:
        seconds (int): 倒数秒数
        logger (logging.Logger): 日志记录器
    """
    for remaining in range(seconds, 0, -1):
        # 创建简单的文本进度条
        progress_bar_length = 30
        completed_length = int(progress_bar_length * (seconds - remaining) / seconds)
        progress_bar = '█' * completed_length + '-' * (progress_bar_length - completed_length)
        
        # 显示倒数时间和进度条
        print(f"\r等待中... [{progress_bar}] {remaining}s 剩余", end='', flush=True)
        time.sleep(1)
    
    # 清除倒数计时器行
    print("\r" + " " * 50 + "\r", end='')


def monitor_dns_and_ping(domains, dns_servers=None, ping_count=4, interval=300, excel_filename="result/dns_ping_monitor_results.xlsx", max_workers=10, output_formats=None):
    """
    定期监控DNS解析和ping测试
    
    Args:
        domains (list): 要监控的域名列表
        dns_servers (list): DNS服务器列表
        ping_count (int): 每次ping的次数
        interval (int): 执行间隔（秒）- 从一个周期开始到下一个周期开始的时间
        excel_filename (str): Excel文件名
        max_workers (int): 线程池最大工作线程数
        output_formats (list): 要输出的文件格式列表
    """
    logger = logging.getLogger(__name__)
    
    # 如果没有提供DNS服务器，则使用系统默认的DNS
    if not dns_servers:
        dns_servers = [None]  # 使用系统默认DNS
    
    while True:
        # 使用当前时间作为本次运行的时间戳
        start_time = time.time()
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        
        for domain in domains:
            for dns_server in dns_servers:
                logger.info(f"Resolving {domain} using DNS server: {dns_server or 'default'}, at {timestamp}")
                
                # 解析域名
                ipv4_addrs_with_type, ipv6_addrs_with_type = resolve_domain(domain, dns_server)
                
                # 合并所有IP地址（保持类型信息）
                all_ips_with_type = ipv4_addrs_with_type + ipv6_addrs_with_type
                
                if not all_ips_with_type:
                    logger.warning(f"No IP addresses found for domain: {domain} at {timestamp}")
                    continue
                
                # 使用线程池对每个IP进行ping测试
                results = []
                with ThreadPoolExecutor(max_workers=max_workers) as executor:
                    # 提交所有ping任务到线程池
                    future_to_ip = {
                        executor.submit(ping_test, ip_with_type['ip'], ping_count): ip_with_type 
                        for ip_with_type in all_ips_with_type
                    }
                    
                    # 收集结果
                    for future in as_completed(future_to_ip):
                        ip_with_type = future_to_ip[future]
                        ip_addr = ip_with_type['ip']
                        record_type = ip_with_type['record_type']
                        
                        try:
                            ping_result = future.result()
                            # 添加IP地址和记录类型到ping结果中
                            ping_result['ip'] = ip_addr
                            ping_result['record_type'] = record_type
                            results.append(ping_result)
                            
                            logger.info(f"Completed ping test for {ip_addr} (resolved via {record_type} record)")
                        except Exception as e:
                            logger.error(f"Error during ping test for {ip_addr}: {e}")
                            # 即使出错也添加失败的结果
                            error_result = {
                                'ip': ip_addr,
                                'record_type': record_type,
                                'avg_latency': None,
                                'packet_loss': 100,
                                'success': False,
                                'ping_details': []
                            }
                            results.append(error_result)
                
                # 在完成域名的所有IP测试后，立即记录结果到日志和Excel，传递DNS服务器信息
                log_results_after_domain_check(timestamp, domain, results, excel_filename, dns_server, output_formats)
        
        # 计算本次执行耗时，等待到下一个间隔开始时间
        elapsed = time.time() - start_time
        sleep_time = max(0, interval - elapsed)
        
        if sleep_time > 0:
            logger.info(f"Current cycle completed in {elapsed:.2f}s. Waiting {sleep_time:.0f}s until next check...")
            countdown_timer(int(sleep_time), logger)
        else:
            logger.info(f"Current cycle took {elapsed:.2f}s, which exceeded the interval of {interval}s. Starting next cycle immediately.")