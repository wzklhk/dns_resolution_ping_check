import subprocess
import platform
import re
import logging


def ping_test(ip_address, count=4):
    """
    对指定IP地址进行ping测试
    
    Args:
        ip_address (str): IP地址
        count (int): ping次数
    
    Returns:
        dict: 包含ping结果的字典
    """
    logger = logging.getLogger(__name__)
    try:
        # 根据操作系统选择ping命令参数
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        command = ['ping', param, str(count), ip_address]
        
        logger.info(f"Ping Test: Starting ping test for {ip_address} with {count} packets")
        result = subprocess.run(command, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.warning(f"Ping Test: Failed ping test for {ip_address}, return code: {result.returncode}")
            return {
                'ip': ip_address,
                'avg_latency': None,
                'packet_loss': 100,
                'success': False,
                'ping_details': []  # 添加详细ping结果
            }
        
        output = result.stdout
        logger.debug(f"Ping Test: Raw output for {ip_address}: {output}")
        
        # 解析ping结果
        ping_details = []  # 存储每次ping的详细信息
        
        if platform.system().lower() == 'windows':
            # 解析Windows ping输出，提取每次ping的时间
            # 匹配形如 "来自 192.168.1.1 的回复: 字节=32 时间=25ms TTL=58" 的行
            reply_matches = re.findall(r'(来自|Reply from).*?时间=(\d+)ms', output)
            for i, match in enumerate(reply_matches):
                time_ms = float(match[1])
                ping_details.append({
                    'sequence': i+1,
                    'time_ms': time_ms
                })
                logger.info(f"Ping Test: {ip_address}, Ping #{i+1}: {time_ms}ms")
            
            # 解析平均延迟
            avg_latency = None
            avg_match = re.search(r'(平均|Average).*?[=:]\s*(\d+)', output)
            if not avg_match:
                avg_match = re.search(r'(平均|Average)[=:]\s*(\d+)', output)
            if not avg_match:
                avg_match = re.search(r'(平均往返时间|Average.*?RTT)\s*[=:]\s*(\d+)', output)
            if avg_match:
                avg_latency = float(avg_match.group(2))
            
            # 计算丢包率
            packet_loss = 0
            loss_match = re.search(r'(\d+)%\s*(丢失|loss)', output)
            if loss_match:
                packet_loss = float(loss_match.group(1))
        else:
            # 解析Unix/Linux ping输出
            # 匹配每次ping的结果，如 "64 bytes from 192.168.1.1: icmp_seq=1 ttl=64 time=1.23 ms"
            reply_matches = re.findall(r'icmp_seq=(\d+).*?time=([\d.]+)\s*ms', output)
            for match in reply_matches:
                seq_num = int(match[0])
                time_ms = float(match[1])
                ping_details.append({
                    'sequence': seq_num,
                    'time_ms': time_ms
                })
                logger.info(f"Ping Test: {ip_address}, Ping #{seq_num}: {time_ms}ms")
            
            # 解析平均延迟
            avg_latency = None
            avg_match = re.search(r'rtt.*?avg = ([\d.]+)/', output)
            if avg_match:
                values = avg_match.group(1).split('/')
                if len(values) > 1:
                    avg_latency = float(values[1])  # 平均值通常是第二个值
                else:
                    avg_latency = float(values[0])
            
            # 提取丢包率
            loss_match = re.search(r'(\d+)% packet loss', output)
            packet_loss = float(loss_match.group(1)) if loss_match else 0
        
        # 如果没有计算出平均延迟，基于ping详情计算
        if avg_latency is None and ping_details:
            total_time = sum(detail['time_ms'] for detail in ping_details)
            avg_latency = total_time / len(ping_details)
        
        logger.info(f"Ping Test: Completed for {ip_address} - Avg Latency: {avg_latency}ms, Packet Loss: {packet_loss}%, Total Packets: {len(ping_details)}/{count}")
        return {
            'ip': ip_address,
            'avg_latency': avg_latency,
            'packet_loss': packet_loss,
            'success': True,
            'ping_details': ping_details
        }
    
    except Exception as e:
        logger.error(f"Ping Test: Error pinging {ip_address}: {e}")
        return {
            'ip': ip_address,
            'avg_latency': None,
            'packet_loss': 100,
            'success': False,
            'ping_details': []
        }