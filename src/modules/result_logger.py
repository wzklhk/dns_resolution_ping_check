import os
import pandas as pd
import json
import logging
from datetime import datetime


def setup_logging():
    """设置日志记录"""
    # 创建带时间戳的日志文件名，保存在log目录
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = os.path.join("log", f"dns_ping_monitor_{timestamp}.log")
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_filename),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__), log_filename


def log_results_to_excel(results_data, excel_filename):
    """
    将结果数据写入Excel文件
    
    Args:
        results_data (list): 结果数据列表
        excel_filename (str): Excel文件名
    """
    if not results_data:  # 如果没有数据，则不写入
        return
    
    # 确保输出目录存在
    output_dir = os.path.dirname(excel_filename)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    df = pd.DataFrame(results_data)
    
    # 如果Excel文件已存在，则追加数据到现有数据之后
    if os.path.exists(excel_filename):
        existing_df = pd.read_excel(excel_filename)
        combined_df = pd.concat([existing_df, df], ignore_index=True)
        combined_df.to_excel(excel_filename, index=False)
    else:
        df.to_excel(excel_filename, index=False)


def log_results_to_csv(results_data, csv_filename):
    """
    将结果数据写入CSV文件
    
    Args:
        results_data (list): 结果数据列表
        csv_filename (str): CSV文件名
    """
    if not results_data:  # 如果没有数据，则不写入
        return
    
    # 确保输出目录存在
    output_dir = os.path.dirname(csv_filename)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    df = pd.DataFrame(results_data)
    
    # 如果CSV文件已存在，则追加数据到现有数据之后
    if os.path.exists(csv_filename):
        existing_df = pd.read_csv(csv_filename)
        combined_df = pd.concat([existing_df, df], ignore_index=True)
        combined_df.to_csv(csv_filename, index=False)
    else:
        df.to_csv(csv_filename, index=False)


def log_multiple_formats(results_data, base_filename, output_formats=None):
    """
    将结果数据写入多种格式的文件
    
    Args:
        results_data (list): 结果数据列表
        base_filename (str): 基础文件名（不含扩展名）
        output_formats (list): 要输出的文件格式列表，如['excel', 'csv']
    """
    if not results_data:  # 如果没有数据，则不写入
        return

    if output_formats is None:
        output_formats = ['excel', 'csv']  # 默认输出两种格式

    # 生成不同格式的文件名
    for fmt in output_formats:
        if fmt == 'excel':
            excel_filename = f"{base_filename}.xlsx"
            log_results_to_excel(results_data, excel_filename)
        elif fmt == 'csv':
            csv_filename = f"{base_filename}.csv"
            log_results_to_csv(results_data, csv_filename)


def log_results_after_domain_check(timestamp, domain, resolved_ips_with_latency, excel_filename, dns_server=None, output_formats=None):
    """
    在完成域名检查后记录测试结果到日志和多种格式文件
    
    Args:
        timestamp (str): 时间戳
        domain (str): 域名
        resolved_ips_with_latency (list): 包含IP和延迟信息的列表
        excel_filename (str): Excel文件名（带扩展名）
        dns_server (str): DNS服务器地址
        output_formats (list): 要输出的文件格式列表
    """
    logger = logging.getLogger(__name__)
    
    # 准备Excel数据
    excel_data = []
    
    for ip_data in resolved_ips_with_latency:
        ip_addr = ip_data['ip']
        latency = ip_data['avg_latency']
        packet_loss = ip_data['packet_loss']
        success = ip_data['success']
        record_type = ip_data.get('record_type', 'Unknown')  # DNS请求类型(A/AAAA)
        ping_details = ip_data.get('ping_details', [])  # ping的详细信息
        
        # 创建包含DNS解析和ping详细信息的JSON对象
        details_json = {
            'dns_resolution': {
                'domain': domain,
                'dns_server': dns_server or 'default',
                'record_type': record_type
            },
            'ping_tests': ping_details
        }
        
        if success and latency is not None:
            log_msg = f"Time: {timestamp}, Domain: {domain}, DNS Server: {dns_server or 'default'}, Record Type: {record_type}, IP: {ip_addr}, Latency: {latency}ms"
            excel_data.append({
                'Time': timestamp,
                'Domain': domain,
                'DNS_Server': dns_server or 'default',
                'Record_Type': record_type,
                'IP': ip_addr,
                'Latency_ms': latency,
                'Packet_Loss_%': packet_loss,
                'Status': 'Success',
                'Details': json.dumps(details_json, ensure_ascii=False, indent=2)
            })
        elif success:
            log_msg = f"Time: {timestamp}, Domain: {domain}, DNS Server: {dns_server or 'default'}, Record Type: {record_type}, IP: {ip_addr}, Latency: N/A, Packet Loss: {packet_loss}%"
            excel_data.append({
                'Time': timestamp,
                'Domain': domain,
                'DNS_Server': dns_server or 'default',
                'Record_Type': record_type,
                'IP': ip_addr,
                'Latency_ms': None,
                'Packet_Loss_%': packet_loss,
                'Status': 'Success',
                'Details': json.dumps(details_json, ensure_ascii=False, indent=2)
            })
        else:
            log_msg = f"Time: {timestamp}, Domain: {domain}, DNS Server: {dns_server or 'default'}, Record Type: {record_type}, IP: {ip_addr}, Ping Failed"
            excel_data.append({
                'Time': timestamp,
                'Domain': domain,
                'DNS_Server': dns_server or 'default',
                'Record_Type': record_type,
                'IP': ip_addr,
                'Latency_ms': None,
                'Packet_Loss_%': 100,
                'Status': 'Failed',
                'Details': json.dumps(details_json, ensure_ascii=False, indent=2)
            })
        
        logger.info(log_msg)
    
    # 提取基础文件名（去掉扩展名）
    base_filename = excel_filename.rsplit('.', 1)[0]
    
    # 在完成域名检查后写入多种格式的文件
    log_multiple_formats(excel_data, base_filename, output_formats)