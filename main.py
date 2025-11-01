import pynetbox
import os
from dotenv import load_dotenv
from pyzabbix import ZabbixAPI
import csv
from comparison import comparison_ip

ip_zabbix = []
ip_netbox = []

ip_zabbix_csv_path = "./files/ip_zabbix.csv"
ip_netbox_csv_path = "./files/ip_netbox.csv"


load_dotenv()

# неплохая проверка, предложенная ИИ. Надо разобраться с ней, а также у меня в коде os.getenv вызывается два раза для каждой переменной. Лучше вынести в отдельную переменную. Вместо 10 вызовов - 5.
if not all([os.getenv("NETBOX_URL"), os.getenv('NETBOX_TOKEN'), os.getenv("CA_CERT_PATH"), os.getenv('ZABBIX_URL'), os.getenv('ZABBIX_TOKEN')]):
    raise ValueError("Не все переменные окружения заданы!")


# здесь тоже непонятно. Если неправильный путь, то он ругаться не будет. Просто продолжит выполнять дальше. Объект не соберется, выполнение прервется на других этапах
# env не отследишь, но если ошибка с URL, то он сам отловит. С токеном - аналогично. Нет смысла в отлове.

nb = pynetbox.api(
url=os.getenv("NETBOX_URL"),
    token=os.getenv('NETBOX_TOKEN'),
    threading=True
)


nb.http_session.verify = zabbix_cert = os.getenv("CA_CERT_PATH")



loopback_ips = nb.ipam.ip_addresses.filter(status="active", role="loopback")
for ip in loopback_ips:
    ip_netbox.append(ip.address[0:-3])

# тоже не нужен try. Если файла нет - создаст.
with open(ip_netbox_csv_path, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(ip_netbox)

# тоже непонятно, как ловить. Ловится уже в классе.
zapi = ZabbixAPI(
    os.getenv('ZABBIX_URL'),
    )

zapi.session.verify = zabbix_cert

zapi.login(api_token=os.getenv('ZABBIX_TOKEN'))



interfaces_snmp = zapi.hostinterface.get()

for interface in interfaces_snmp:
    ip_zabbix.append(interface["ip"])



with open("./files/ip_zabbix.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(ip_zabbix)

with open("./files/result", "w", encoding="utf-8") as file:
    file.write(comparison_ip(ip_zabbix_csv_path, ip_netbox_csv_path))