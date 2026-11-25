from networksecurity.components.data_ingestion import DataIngestion
from networksecurity.components.data_validation import DataValidation
from networksecurity.components.data_transformation import DataTransformation

from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging
from networksecurity.entity.config_entity import DataIngestionConfig,TrainingPipelineConfig,DataValidationConfig,DataTransformationConfig

import sys

if __name__=="__main__":
    try:
        trainingpipelineconfig=TrainingPipelineConfig()
        dataingestionconfig=DataIngestionConfig(trainingpipelineconfig)
        datavalidationconfig=DataValidationConfig(trainingpipelineconfig)
        dataingestion=DataIngestion(dataingestionconfig)
        datatransformationconfig=DataTransformationConfig(trainingpipelineconfig)
       
        logging.info("initiate data ingestion")
        dataingestionartifact=dataingestion.initiate_data_ingestion()
        logging.info("Data Ingestion completed")



        datavalidation=DataValidation(dataingestionartifact,datavalidationconfig)



        logging.info("initiate data validation")
        data_validation_artifact=datavalidation.initaite_data_validation()
        logging.info("data validation completed")

        print(data_validation_artifact)



        logging.info("data transformation started")
        datatranformation=DataTransformation(datatransformationconfig,data_validation_artifact)
        data_transformation_artifact=datatranformation.initiate_data_tranformation()
        logging.info("data transformation completed")



        print(data_transformation_artifact)


    except Exception as e:
        raise NetworkSecurityException(e,sys)

