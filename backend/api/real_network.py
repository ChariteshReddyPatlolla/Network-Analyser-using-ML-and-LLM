import psutil
import subprocess
import time
import re

def get_real_network_data():
    data = {
        'Latency': 25.0,
        'Bandwidth': 150.0,
        'PacketLoss': 0.0,
        'Jitter': 2.0,
        'Throughput': 0.0,
        'SignalStrength': -60.0,
        'NetworkType': 'WiFi'
    }
    
    # 1. Measure Latency and Packet Loss using ping to 8.8.8.8
    try:
        # ping 4 times
        output = subprocess.check_output("ping 8.8.8.8 -n 4", shell=True).decode('utf-8')
        
        # Extract packet loss
        loss_match = re.search(r'\((\d+)% loss\)', output)
        if loss_match:
            data['PacketLoss'] = float(loss_match.group(1))
            
        # Extract latency
        latency_match = re.search(r'Average = (\d+)ms', output)
        if latency_match:
            data['Latency'] = float(latency_match.group(1))
            
        # Extract jitter (difference between min and max ping)
        min_match = re.search(r'Minimum = (\d+)ms', output)
        max_match = re.search(r'Maximum = (\d+)ms', output)
        if min_match and max_match:
            data['Jitter'] = float(max_match.group(1)) - float(min_match.group(1))
    except Exception as e:
        print(f"Ping failed: {e}")

    # 2. Measure throughput using psutil
    try:
        io_1 = psutil.net_io_counters()
        time.sleep(1) # wait 1 second to calculate speed
        io_2 = psutil.net_io_counters()
        
        bytes_sent = io_2.bytes_sent - io_1.bytes_sent
        bytes_recv = io_2.bytes_recv - io_1.bytes_recv
        total_bytes_per_sec = bytes_sent + bytes_recv
        
        # Convert to Mbps
        throughput_mbps = (total_bytes_per_sec * 8) / 1_000_000
        data['Throughput'] = round(throughput_mbps, 2)
        
        # Estimate bandwidth as max(100, throughput * 1.5)
        data['Bandwidth'] = round(max(100.0, throughput_mbps * 1.5), 2)
    except Exception as e:
        print(f"Throughput calculation failed: {e}")

    # 3. Measure WiFi Signal Strength (Windows specific)
    try:
        output = subprocess.check_output("netsh wlan show interfaces", shell=True).decode('utf-8')
        signal_match = re.search(r'Signal\s+:\s+(\d+)%', output)
        if signal_match:
            signal_quality = int(signal_match.group(1))
            # Convert percentage (0-100) to dBm (-100 to -50)
            # Roughly: dBm = (Signal% / 2) - 100
            dbm = (signal_quality / 2) - 100
            data['SignalStrength'] = round(dbm, 1)
            data['NetworkType'] = 'WiFi'
        else:
            data['NetworkType'] = 'Ethernet'
    except Exception as e:
        print(f"Signal strength calculation failed: {e}")
        data['NetworkType'] = 'Ethernet'

    return data

if __name__ == "__main__":
    print(get_real_network_data())
