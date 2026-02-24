
import joblib
from sklearn.preprocessing import StandardScaler 
from sklearn.decomposition import PCA 
import pandas as pd 

def predict(data):
    model =  joblib.load('onesvm.pkl')
    #  chuan hoa du lieu dau vao 
    scaler = StandardScaler()
    data_scaler =  scaler.fit_transform(data)
    #  giam chieu du lieu xuong con 95 % 
    pca = PCA(n_components=0.95)
    pca_data_input  =  pca.fit_transform(data_scaler)
    
    #  chuan đoán 
    y_pred = model.predict(pca_data_input)
    
    
    return y_pred
    
