import dns.resolver  # Requires dnspython package: pip install dnspython
import logging


def resolve_domain(domain, dns_server=None):
    """
    解析域名获取IPv4和IPv6地址
    
    Args:
        domain (str): 要解析的域名
        dns_server (str): 指定的DNS服务器地址
    
    Returns:
        tuple: (ipv4_list, ipv6_list) - 每个列表中的元素为{'ip': address, 'record_type': 'A'/'AAAA'}
    """
    logger = logging.getLogger(__name__)
    resolver = dns.resolver.Resolver()
    
    if dns_server:
        resolver.nameservers = [dns_server]
    
    ipv4_addresses = []
    ipv6_addresses = []
    
    try:
        # 获取A记录 (IPv4)
        try:
            answers_v4 = resolver.resolve(domain, 'A')
            ipv4_addresses = [{'ip': answer.address, 'record_type': 'A'} for answer in answers_v4]
            logger.info(f"DNS Query: Resolved A records for {domain} using {dns_server or 'default'} -> {[item['ip'] for item in ipv4_addresses]}")
        except dns.resolver.NXDOMAIN:
            logger.warning(f"DNS Query: No A record found for {domain} using {dns_server or 'default'}")
        except dns.resolver.NoAnswer:
            logger.info(f"DNS Query: No A record for {domain} using {dns_server or 'default'}")
        except dns.resolver.Timeout:
            logger.error(f"DNS Query: Timeout resolving A record for {domain} using {dns_server or 'default'}")
        except Exception as e:
            logger.error(f"DNS Query: Error resolving A record for {domain} using {dns_server or 'default'}: {e}")
        
        # 获取AAAA记录 (IPv6)
        try:
            answers_v6 = resolver.resolve(domain, 'AAAA')
            ipv6_addresses = [{'ip': answer.address, 'record_type': 'AAAA'} for answer in answers_v6]
            logger.info(f"DNS Query: Resolved AAAA records for {domain} using {dns_server or 'default'} -> {[item['ip'] for item in ipv6_addresses]}")
        except dns.resolver.NXDOMAIN:
            logger.warning(f"DNS Query: No AAAA record found for {domain} using {dns_server or 'default'}")
        except dns.resolver.NoAnswer:
            logger.info(f"DNS Query: No AAAA records for {domain} using {dns_server or 'default'}")
        except dns.resolver.Timeout:
            logger.error(f"DNS Query: Timeout resolving AAAA record for {domain} using {dns_server or 'default'}")
        except Exception as e:
            logger.error(f"DNS Query: Error resolving AAAA record for {domain} using {dns_server or 'default'}: {e}")
    
    except Exception as e:
        logger.error(f"DNS Query: Error resolving domain {domain} using {dns_server or 'default'}: {e}")
    
    return ipv4_addresses, ipv6_addresses