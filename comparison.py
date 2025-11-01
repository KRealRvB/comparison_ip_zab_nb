import csv

def comparison_ip(ip_netbox, ip_zabbix):
    with open(ip_zabbix, "r") as zf, open(ip_netbox, "r") as nf:
        zabbix_ips = {row[0] for row in csv.reader(zf)}
        netbox_ips = {row[0] for row in csv.reader(nf)}
    only_in_zabbix = zabbix_ips - netbox_ips
    only_in_netbox = netbox_ips - zabbix_ips
    return f"IP-адреса только в Zabbix: {only_in_zabbix}\nIP-адреса только в Netbox {only_in_netbox}"

