from abc import ABC, abstractmethod
import json
from xml.etree.ElementTree import indent

from requests import get
from pathlib import Path


class BaseAirplaneAPI(ABC):
    """Абстрактный класс для работы с API сервисами"""
    @abstractmethod
    def get_airplanes(self, country:str):
        pass


class AirplaneAPI(BaseAirplaneAPI):
    """Класс для получения координат стран и информации о самолете"""

    country: str # страна регистрации
    velocity: float # скорость полета
    geo_altitude: float # геометрическая высота
    ICAO24: str # уникальный идентификатор борта
    true_track: float # курс в градусах
    longitude: float # долгота
    latitude: float # широта

    def __init__(self):
        self.__openstreetmap_url = 'https://nominatim.openstreetmap.org/search'
        self.__opensky_url  = 'https://opensky-network.org/api/states/all?'
        self.__aeroplanes = None

    def get_airplanes(self, country: str):
        """Метод получения географических координат страны"""

        self.country = country
        headers_nominatim = {
            'User-Agent': 'test-app'
        }
        params_nominatim = {
            'country': country,
            'format': 'json',
            'limit': 1
        }
        response = get(url=self.__openstreetmap_url,headers=headers_nominatim, params=params_nominatim)
        data = response.json()

        geo_coordinates = data[0].get('boundingbox')
        params_open_sky = {
            'lamin': geo_coordinates[0],
            'lamax': geo_coordinates[1],
            'lomin': geo_coordinates[2],
            'lomax': geo_coordinates[3]
        }
        response = get(url=self.__opensky_url, params=params_open_sky)
        self.__aeroplanes = response.json()

        data_airplane = []

        for state in self.__aeroplanes.get('states', []):
            dict_data = {
                f'{state[1]}': {
                    'country': state[2],
                    'callsign': state[1],
                    'ICAO24': state[0],
                    'longitude': state[5],
                    'latitude': state[6],
                    'on_ground': state[8],
                    'velocity': state[9],
                    'true_track': state[10]
                }
            }
            data_airplane.append(dict_data)

        result = {
            'time': self.__aeroplanes['time'],
            'flights': data_airplane
        }

        return json.dumps(result, indent=4, ensure_ascii=False)


class BaseFile(ABC):
    """Абстрактный класс для работы с файлами"""
    @abstractmethod
    def add_info(self, path, data):
        pass

    @abstractmethod
    def get_info(self, path: str):
        pass

    @abstractmethod
    def del_info(self, target_time):
        pass


class JSONFileInfo(BaseFile):
    """Класс для сохранения и удаления информации о самолетах"""
    __path_file: str
    __data: str

    def __init__(self):
        # определяем путь файла к директории data
        root_dir = Path(__file__).parent.parent
        self.__data_dir = root_dir / 'data'

    def add_info(self, data, filename: str='planes.json'):
        """Метод добавления информации о самолетах в JSON-файл"""
        all_data = []
        try:
            if isinstance(data, str):
                self.__data = json.loads(data)
        except json.JSONDecodeError:
            print("ОШИБКА: Переданная строка не является валидным JSON")
            return []

        try:
            self.__path_file = self.__data_dir / filename
            with open(self.__path_file, 'r', encoding='utf-8') as f_plane:
                all_data = json.load(f_plane)
                if not isinstance(all_data, list):
                    all_data = [all_data]
        except FileNotFoundError:
            print(f'Файла {self.__path_file} не существует')
        except Exception as e:
            print(f'Ошибка при чтении: {e}')

        all_data.append(self.__data)

        with open(self.__path_file, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, ensure_ascii=False, indent=4)

    def get_info(self, path: str='planes.json'):
        """Метод получения информации о самолетах из JSON-файл"""
        self.__path_file = self.__data_dir / path
        try:
            with open(self.__path_file, 'r', encoding='utf-8') as f_plane:
                return json.load(f_plane)
        except FileNotFoundError:
            print(f'Файла {self.__path_file} не существует')
            return []
        except json.JSONDecodeError:
            print(f'Файл {self.__path_file} пуст')
            return []

    def del_info(self, path, target_time):
        """Метод удаления информации из файла"""

        self.__path_file = self.__data_dir / path
        all_data = []

        try:
            with open(self.__path_file, 'r', encoding='utf-8') as f_plane:
                all_data = json.load(f_plane)

                if not isinstance(all_data, list):
                    print(f"Предупреждение: Файл '{path}' не содержит списка. Данные не удалены.")
                    return []
        except json.JSONDecodeError:
            print(f"Предупреждение: Файл '{path}' пуст или поврежден. Данные не удалены.")
            return
        except Exception as e:
            print(f"Ошибка при чтении файла '{path}': {e}")
            return

        updated_data = [item for item in all_data if item.get('time') != target_time]

        with open(self.__path_file, 'w', encoding='utf-8') as f_plane:
            json.dump(updated_data, f_plane, indent=4, ensure_ascii=False)
            print(f"Запись с 'time' = {target_time} успешно удалена из '{path}'.")




api = AirplaneAPI()
data_plane = api.get_airplanes('Portugal')
inf = JSONFileInfo()
inf.add_info(data_plane,'planes.json')
print(inf.get_info())

new_plane = api.get_airplanes('France')

print('\n\n--------------------------------------------\n\n')

print(inf.get_info())




