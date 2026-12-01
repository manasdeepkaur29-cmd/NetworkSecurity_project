import os
import sys
import numpy as np
import pandas as pd
from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging
from networksecurity.entity.artifact_entity import DataValidationArtifact,DataTransformationArtifact
from networksecurity.constant.training_pipeline import TARGET_COLUMN,DATA_TRANSFORMATION_IMPUTER_PARAMS
from networksecurity.entity.config_entity import DataTransformationConfig
from networksecurity.utils.main_utils.utils import save_numpy_array_data,save_object
from sklearn.impute import KNNImputer
from sklearn.pipeline import Pipeline



class DataTransformation:
    def __init__(self,data_transformation_config:DataTransformationConfig,data_validation_artifact:DataValidationArtifact):
        try:
             self.data_transformation_config=data_transformation_config
             self.data_validation_config=data_validation_artifact
        except Exception as e:
             raise NetworkSecurityException(e,sys)
             
        

    @staticmethod
    def read_data(file_path):
            try:
                return pd.read_csv(file_path)
            except Exception as e:
                raise NetworkSecurityException(e,sys)

    def get_data_transformer_object(self)->Pipeline:
        logging.info('initialized KNN imputer')
        try:
             imputer:KNNImputer=KNNImputer(**DATA_TRANSFORMATION_IMPUTER_PARAMS)
             processor:Pipeline=Pipeline([('imputer',imputer)])
             return processor
        except Exception as e:
              raise NetworkSecurityException(e,sys)
    


    def initiate_data_tranformation(self)->DataTransformationArtifact:
         logging.info("entered inititae_data_transformation method of datatransformation class")
         try:
              train_dataframe=self.read_data(self.data_validation_config.valid_train_file_path)
              test_dataframe=self.read_data(self.data_validation_config.valid_test_file_path)

              input_feature_for_train_dataframe=train_dataframe.drop(TARGET_COLUMN,axis=1)
              input_feature_for_test_dataframe=test_dataframe.drop(TARGET_COLUMN,axis=1)
              target_feature_for_train_dataframe=train_dataframe[TARGET_COLUMN]
              target_feature_for_train_dataframe=target_feature_for_train_dataframe.replace(-1,0)
              target_feature_for_test_dataframe=test_dataframe[TARGET_COLUMN]
              target_feature_for_test_dataframe=target_feature_for_test_dataframe.replace(-1,0)

              preprocessor_obj=self.get_data_transformer_object()

              ## train

              input_feature_train_array=preprocessor_obj.fit_transform(input_feature_for_train_dataframe)
              target_feature_train_array=target_feature_for_train_dataframe.to_numpy()

              ## test
              input_feature_test_array=preprocessor_obj.transform(input_feature_for_test_dataframe)

              target_feature_test_array=target_feature_for_test_dataframe.to_numpy()

              ##concat
              train_arr=np.c_[input_feature_train_array,target_feature_train_array]
              test_arr=np.c_[input_feature_test_array,target_feature_test_array]

              save_numpy_array_data(self.data_transformation_config.transformed_train_file_path,train_arr)

              save_numpy_array_data(self.data_transformation_config.transformed_test_file_path,test_arr)

              save_object(self.data_transformation_config.transformed_object_file_path,preprocessor_obj)

              save_object("final_model/preprocessor.pkl",preprocessor_obj)

              data_transformation_artifact = DataTransformationArtifact(
                   transformed_object_file_path=self.data_transformation_config.transformed_object_file_path,
                   transformed_train_file_path=self.data_transformation_config.transformed_train_file_path,
                   transformed_test_file_path=self.data_transformation_config.transformed_test_file_path
              )

              return data_transformation_artifact

              


         except Exception as e:
              raise NetworkSecurityException(e,sys)
