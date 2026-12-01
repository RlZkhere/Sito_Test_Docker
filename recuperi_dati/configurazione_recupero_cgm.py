from configurazione_webdriver import *
import pytest
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import *
base_dir = os.path.dirname(os.path.abspath(__file__))
file_pwd = os.path.join(base_dir, '.pwd_cgm.txt')
file_listasku = os.path.join(base_dir, '../storage/CGM/listasku.csv')
listasku=[]
lista_pwd=[]
with open(file_pwd,'r') as file:
 for riga in file:
  lista_pwd.append(riga.strip())
with open(file_listasku,'r') as file:
 for riga in file:
  listasku.append(riga.strip())
browser=webdriver.Chrome(options=opzioni)
