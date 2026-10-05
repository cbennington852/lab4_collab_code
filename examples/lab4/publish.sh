mosquitto_pub -h "129.101.132.209" -p 1883 -t "home/livingroom/light" -m "ON"



mosquitto_sub -h "129.101.132.209" -p 1883 -t "home/livingroom/light"