from configurazione_recupero_cgm import *
from configurazione_webdriver import *
base_dir = os.path.dirname(os.path.abspath(__file__))
file_log = os.path.join(base_dir, '../storage/CGM/log.csv')
file_ean = os.path.join(base_dir, '../storage/CGM/ean.csv')
def scrivi_file(file_x,valore):
 with open(os.path.join(base_dir, '../storage/CGM/')+file_x+'.csv','a') as file:
  for x in valore:
   print(x,file=file)      
def scrivi_log(riga):
 with open(file_log,'a') as file:
  print(riga,file=file)
def elemento_caricato(tempo,tipo): #CONTROLLO CARICAMENTO PAGINA
 try:   
  x=WebDriverWait(browser,tempo).until(EC.presence_of_element_located(tipo))  
  return 0
 except TimeoutException:
  return 1
def controllo_avanzamento(tempo,tipo): #DEVE RITORNARE 0 IL CONTROLLO
 assert elemento_caricato(tempo,tipo) == 0
def recupero_ean(codice):
 lista_codici_tg=[]
 try:
  assert len(browser.find_element(By.ID,'Taglia').find_elements(By.XPATH,".//option[@value and text() != 'Unico']")) > 0
  lista_taglie=browser.find_element(By.ID,'Taglia').find_elements(By.TAG_NAME,'option')
  for taglia in lista_taglie:
   conta_tentativi=int(0)
   taglia_attuale=browser.find_element(By.ID,'Taglia').find_element(By.XPATH,".//option[@data-select2-id]").get_attribute('innerText').strip()
   try:
    EAN=browser.find_elements(By.XPATH,"//p[contains(text(),'EAN: ') and contains(@class,'pb-0')]")[0].get_attribute('innerText').strip().replace('EAN:','').replace(' ','')
   except (NoSuchElementException,IndexError):
    scrivi_log('EAN NON TROVATO per articolo: '+codice+'-'+taglia)
    continue   
   if codice+'-'+taglia_attuale+';'+EAN not in lista_codici_tg:
    lista_codici_tg.append(codice+'-'+taglia_attuale+';'+EAN)
   taglia.click()
   while browser.find_element(By.ID,'Taglia').find_element(By.XPATH,".//option[@data-select2-id]").get_attribute('innerText').strip() == taglia_attuale and conta_tentativi <= 5:
    conta_tentativi=conta_tentativi+1
    time.sleep(1)
    if browser.find_element(By.ID,'Taglia').find_element(By.XPATH,".//option[@data-select2-id]").get_attribute('innerText').strip() != taglia_attuale:
     conta_tentativi=0
     break
   if conta_tentativi != 0:
    scrivi_log('Errore recupero Taglia '+taglia_attuale+' per articolo: '+codice)
  taglia_attuale=browser.find_element(By.CLASS_NAME,'select2-selection__rendered').get_attribute('innerText').strip() #QUESTO BLOCCO SERVER PER PRENDERE ANCHE L ULTIMA TAGLIA
  EAN=browser.find_elements(By.XPATH,"//p[contains(text(),'EAN: ') and contains(@class,'pb-0')]")[0].get_attribute('innerText').strip().replace('EAN:','').replace(' ','')
  lista_codici_tg.append(codice+'-'+taglia_attuale+';'+EAN)
 except (AssertionError,NoSuchElementException):
  lista_codici_tg=[]
  try:
   EAN=browser.find_elements(By.XPATH,"//p[contains(text(),'EAN: ') and contains(@class,'pb-0')]")[0].get_attribute('innerText').strip().replace('EAN:','').replace(' ','')
  except (NoSuchElementException,IndexError):
   EAN=''
   lista_codici_tg=[]   
  lista_codici_tg.append(codice+';'+EAN)  
 return lista_codici_tg    
def recupera_dati(url,sku):
 descrizione_ok=''
 titolo_prodotto=''
 articoli_presenti=0
 correlati=[]
 lista_dati=[]
 browser.execute_script("window.open('')")
 browser.switch_to.window(browser.window_handles[1])
 browser.get(url)
 try:
  controllo_avanzamento(10,(By.XPATH,"//p[contains(text(),'Codice Articolo')]"))
  try: #BLOCCO CORRELATI
   assert browser.find_elements(By.XPATH,"//h3[contains(text(),'Compatibili')]")[0].get_attribute('innerText') == 'Articoli Compatibili'
  except (AssertionError,IndexError):
   scrivi_log('Blocco ricambi non trovato')
   articoli_presenti=1   
  if articoli_presenti == 0: 
   lista_correlati=browser.find_elements(By.XPATH,"//h3[contains(text(),'Compatibili')]")[0].find_element(By.XPATH,"..").find_elements(By.XPATH,".//a[contains(@href,'/prodotto/') and not(@class)]")
   for correlato in lista_correlati:
    try:
     codice_correlato=correlato.find_elements(By.TAG_NAME,'small')[0].get_attribute('innerText').strip()
     nome_correlato=correlato.find_elements(By.TAG_NAME,'h5')[0].get_attribute('innerText').strip()
     correlati.append(sku+';'+codice_correlato+';'+nome_correlato)   
    except NoSuchElementException:
     scrivi_log('Errore recupero ricambio per '+str(sku))
  try:
   assert len(browser.find_elements(By.CLASS_NAME,'card-title')[0].get_attribute('innerText')) > 1
   titolo_prodotto=browser.find_elements(By.CLASS_NAME,'card-title')[0].get_attribute('innerText').strip()
  except (AssertionError,NoSuchElementException):
   scrivi_log('Nome non trovato per '+str(sku))
  if titolo_prodotto != '':
   try:  
    descrizioni=browser.find_elements(By.XPATH,"//p[contains(@class,'fnt-size-15')]")
    for descrizione in descrizioni:
     try:
      assert 'PREZZO ' not in descrizione.get_attribute('innerText')
     except AssertionError:
      continue 
     descrizione_ok=descrizione.get_attribute('innerText').replace('\n',' ').replace(';',',').strip()
   except NoSuchElementException:
    descrizione=''
   lista_dati.append(sku+';'+titolo_prodotto+';'+descrizione_ok)    
 except NoSuchElementException:
  try:
   titolo=browser.find_element(By.ID,'card-title').get_attribute('innerText')
   assert len(titolo) > 1
   scrivi_log('Codice non trovato per la pagina'+url)
  except (AssertionError,NoSuchElementException):   
   scrivi_log('Pagina non caricata correttamente per il codice '+sku) 
 finally:
  lista_ean=recupero_ean(sku)
  browser.close()
  browser.switch_to.window(browser.window_handles[0])  
 return lista_dati,correlati,lista_ean  
browser.get('https://portal.cgmitalia.net/')
controllo_avanzamento(10,(By.ID,'username')) 
assert browser.find_element(By.ID,'username').get_attribute('placeholder') == 'Inserisci il tuo nome utente' #CONTROLLA CHE SIA ELEMENTO CORRETTO
browser.find_element(By.ID,'username').send_keys(lista_pwd[0])
time.sleep(1)
assert browser.find_element(By.ID,'password').get_attribute('placeholder') == 'Password' #CONTROLLA CHE SIA ELEMENTO CORRETTO
browser.find_element(By.ID,'password').send_keys(lista_pwd[1])
time.sleep(1)
browser.find_elements(By.XPATH,"//button[@type='submit' and contains(text(),'Login')]")[0].click()
controllo_avanzamento(10,(By.ID,'main-wrapper'))
time.sleep(1)
for valore in listasku:
 link_cerca='https://portal.cgmitalia.net/prodotti-ricerca/'+valore
 browser.get(link_cerca)
 controllo_avanzamento(10,(By.ID,'categoria_info'))
 codice=browser.find_element(By.ID,'categoria_wrapper').find_elements(By.TAG_NAME,'tbody')[0].find_elements(By.XPATH,".//td[@class='text-center' and @tabindex='0']")[0].find_element(By.XPATH,"..") \
 .find_elements(By.XPATH,".//div[@class='row']")[0].find_element(By.TAG_NAME,'div').get_attribute('innerText').strip().replace('\n','')
 assert codice == valore
 link_prodotto=browser.find_element(By.ID,'categoria_wrapper').find_elements(By.TAG_NAME,'tbody')[0].find_elements(By.XPATH,".//td[@class='text-center' and @tabindex='0']")[0].find_element(By.XPATH,"..") \
 .find_element(By.TAG_NAME,'a').get_attribute('href')
 lista_dati,riga_scrivi,dati_ean=recupera_dati(link_prodotto,codice)
 assert len(riga_scrivi) > 0
 scrivi_file('correlati',riga_scrivi)  
 assert len(dati_ean) > 0
 with open(file_ean,'a') as file:
  for riga in dati_ean:
   try:
    assert len(riga.split(';')[1]) == 13
    print(riga,file=file)       
   except AssertionError:
    scrivi_log('EAN NON VALIDO per codice '+riga.split(';')[0])   
 assert len(lista_dati) > 0
 scrivi_file('dati',lista_dati) 
