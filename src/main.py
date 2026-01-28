import argparse
import os
import sys
from datetime import datetime
from modules.result_logger import setup_logging
from modules.config_loader import load_config
from modules.monitor import monitor_dns_and_ping


if __name__ == "__main__":
    
    # 设置日志
    logger, log_filename = setup_logging()
    
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='Monitor DNS resolution and ping latency')
    parser.add_argument('--domains', nargs='+', help='Domains to monitor')
    parser.add_argument('--dns-servers', nargs='+', help='DNS servers to use for resolution')
    parser.add_argument('--ping-count', type=int, default=4, help='Number of ping attempts per IP')
    parser.add_argument('--interval', type=int, default=300, help='Interval between checks in seconds')
    parser.add_argument('--config', type=str, help='Configuration file path (JSON format)')
    parser.add_argument('--excel-file', type=str, help='Excel file to store results')
    parser.add_argument('--max-workers', type=int, default=10, help='Maximum number of worker threads for ping tests')
    
    args = parser.parse_args()
    
    # 如果提供了配置文件，则从中加载配置
    if args.config:
        config = load_config(args.config)
        domains = config.get('domains', [])
        dns_servers = config.get('dns_servers', None)
        ping_count = config.get('ping_count', 4)
        interval = config.get('interval', 300)
        max_workers = config.get('max_workers', 10)  # 从配置文件获取线程数，默认为10
        output_formats = config.get('output_formats', ['excel', 'csv'])  # 从配置文件获取输出格式
        # 从配置文件获取基础文件名，然后添加时间戳
        base_excel_filename = config.get('excel_file', 'dns_ping_monitor_results.xlsx')
        # 分离文件名和扩展名，添加时间戳
        name_part, ext_part = os.path.splitext(base_excel_filename)
        excel_filename = f"result/{name_part}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext_part}"
    else:
        # 使用命令行参数
        if not args.domains:
            print("Please specify domains to monitor using --domains or provide a config file")
            sys.exit(1)
        
        domains = args.domains
        dns_servers = args.dns_servers
        ping_count = args.ping_count
        interval = args.interval
        max_workers = args.max_workers  # 从命令行获取线程数
        output_formats = ['excel', 'csv']  # 默认输出格式
        # 如果命令行中指定了Excel文件名，则使用它并添加时间戳；否则使用带时间戳的默认名称
        if args.excel_file:
            base_excel_filename = args.excel_file
            name_part, ext_part = os.path.splitext(base_excel_filename)
            excel_filename = f"{os.path.dirname(base_excel_filename)}/{name_part}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext_part}" if os.path.dirname(base_excel_filename) else f"result/{name_part}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext_part}"
        else:
            excel_filename = f'result/dns_ping_monitor_results_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    
    logger.info("Starting DNS and ping monitoring...")
    logger.info(f"Monitoring domains: {domains}")
    if dns_servers:
        logger.info(f"Using DNS servers: {dns_servers}")
    else:
        logger.info("Using system default DNS servers")
    logger.info(f"Ping count per IP: {ping_count}")
    logger.info(f"Check interval: {interval} seconds")
    logger.info(f"Max worker threads: {max_workers}")
    logger.info(f"Output formats: {output_formats}")
    logger.info(f"Log file: {log_filename}")
    logger.info(f"Excel file: {excel_filename}")
    
    try:
        monitor_dns_and_ping(domains, dns_servers, ping_count, interval, excel_filename, max_workers, output_formats)
    except KeyboardInterrupt:
        logger.info("Monitoring stopped by user")
    except Exception as e:
        logger.error(f"An error occurred during monitoring: {e}")
        raise