#!/bin/bash

# Start POX Controller
cd ~/pox
./pox.py log.level --DEBUG openflow.of_01 --port=6633 misc.packet_drop_simulator &

sleep 3

# Run Mininet
sudo mn --custom ~/packet-drop-simulator/topology/topo.py \
--topo simpletopo \
--controller=remote,ip=127.0.0.1,port=6633 \
--switch ovsk,protocols=OpenFlow10
