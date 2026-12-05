from machine import I2C, Pin
import time


# Datasheet https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf

I2C_COMMAND_START_PERIODIC_MEASUREMENT = 0x21b1
I2C_COMMAND_READ_MEASUREMENT = 0xec05
I2C_COMMAND_STOP_PERIODIC_MEASUREMENT = 0x3f86
IC2_COMMAND_GET_DATA_READY_STATUS = 0xe4b8

IC2_ADDRESS = 98
DEBUG = False


def debug(msg):
    if (DEBUG):
        print(msg)


def data_to_co2(data):
    debug([hex(b) for b in data])
    raw_int = int.from_bytes(data, "big")
    return raw_int


def data_to_temp(data):
    debug([hex(b) for b in data])
    raw_int = int.from_bytes(data, "big")
    return -45 + (175 * (raw_int / (pow(2, 16) - 1)))  # calculation from datasheet


def data_to_humidity(data):
    debug([hex(b) for b in data])
    raw_int = int.from_bytes(data, "big")
    return 100 * (raw_int / (pow(2, 16) - 1))  # calculation from datasheet

def read_measurement(i2c):
    debug("Running command 'read measurement'")
    debug(i2c.writeto(IC2_ADDRESS, I2C_COMMAND_READ_MEASUREMENT.to_bytes(2, "big")))

    time.sleep_ms(1000)

    debug("Reading measurement")
    data = i2c.readfrom(IC2_ADDRESS, 9)

    debug(f"measurement: {data.hex()} length: {len(data)}")

    # co2, co2, cksum
    co2 = data_to_co2(data[0:2])
    # temp, temp, cksum
    temp = data_to_temp(data[3:5])
    # humidity, humidity, cksum
    humidity = data_to_humidity(data[6:8])

    print(f"co2: {co2} temp: {temp} humidity: {humidity}")


def main():
    time.sleep_ms(1000)

    i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=400000)
    debug("Doing I2c Scan")
    debug(i2c.scan())

    debug("Starting periodic measurement")
    debug(i2c.writeto(IC2_ADDRESS, I2C_COMMAND_START_PERIODIC_MEASUREMENT.to_bytes(2, "big")))
    time.sleep_ms(1000)

    while True:
        time.sleep_ms(1000)
        debug("Get ready status")
        try:
            debug(i2c.writeto(IC2_ADDRESS, IC2_COMMAND_GET_DATA_READY_STATUS.to_bytes(2, "big")))
            time.sleep_ms(1000)
            debug("Reading read status")
            data = i2c.readfrom(IC2_ADDRESS, 3)
            raw_int = int.from_bytes(data[0:2], "big")
            debug(f"status: {raw_int}")
            if (raw_int & 0x7ff) != 0:
                break
        except OSError as err:
            debug(f"couldn't execute 'get_ready_status': {err}")

    for i in range(1, 5):
        try:
            read_measurement(i2c)
            time.sleep_ms(5000)
        except OSError as err:
            debug(f"Error reading measurement: {err}")

    debug(i2c.writeto(IC2_ADDRESS, I2C_COMMAND_STOP_PERIODIC_MEASUREMENT.to_bytes(2, "big")))


main()
