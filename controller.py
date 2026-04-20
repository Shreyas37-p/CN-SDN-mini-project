from pox.core import core
import pox.openflow.libopenflow_01 as of

log = core.getLogger()

BLOCKED_IP = "10.0.0.2"

# MAC learning table
mac_to_port = {}

def _handle_PacketIn(event):
    packet = event.parsed
    dpid = event.connection.dpid

    if dpid not in mac_to_port:
        mac_to_port[dpid] = {}

    in_port = event.port

    if not packet.parsed:
        return

    # Learn source MAC
    mac_to_port[dpid][packet.src] = in_port

    # Handle ARP (ALLOW always)
    if packet.find('arp'):
        out_port = mac_to_port[dpid].get(packet.dst, of.OFPP_FLOOD)

        msg = of.ofp_packet_out()
        msg.data = event.ofp
        msg.actions.append(of.ofp_action_output(port=out_port))
        event.connection.send(msg)
        return

    ip_packet = packet.find('ipv4')

    if ip_packet:
        src_ip = str(ip_packet.srcip)
        dst_ip = str(ip_packet.dstip)

        log.info(f"{src_ip} -> {dst_ip}")

        # 🚫 STRICT DROP (Block if it is the sender OR the receiver)
        if src_ip == BLOCKED_IP or dst_ip == BLOCKED_IP:
            log.info(f"Blocking traffic involving {BLOCKED_IP}")
            return

        # Decide output port
        out_port = mac_to_port[dpid].get(packet.dst, of.OFPP_FLOOD)

        # Install flow rule
        msg = of.ofp_flow_mod()
        msg.match.in_port = in_port
        msg.match.dl_src = packet.src
        msg.match.dl_dst = packet.dst
        msg.actions.append(of.ofp_action_output(port=out_port))
        event.connection.send(msg)

        # Send current packet
        packet_out = of.ofp_packet_out()
        packet_out.data = event.ofp
        packet_out.actions.append(of.ofp_action_output(port=out_port))
        event.connection.send(packet_out)


def launch():
    log.info("Starting Packet Drop Simulator Controller")
    core.openflow.addListenerByName("PacketIn", _handle_PacketIn)