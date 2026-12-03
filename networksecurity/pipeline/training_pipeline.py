import os
import sys
from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging

## import all componenents
from networksecurity.components.data_ingestion import DataIngestion
from networksecurity.components.data_transformation import DataTransformation
from networksecurity.components.data_validation import DataValidation
from networksecurity.components.model_trainer import ModelTrainer

## import config files

from networksecurity.entity.config_entity import TrainingPipelineConfig,DataIngestionConfig,DataTransformationConfig,DataValidationConfig,ModelTrainerConfig

## import artifacts
from networksecurity.entity.artifact_entity import DataIngestionArtifact,DataTransformationArtifact,DataValidationArtifact,ModelTrainerArtifact

from networksecurity.constant.training_pipeline import TRAINING_BUCKET_NAME
from networksecurity.cloud.s3_syncer import S3Sync

## aim is to run these pipeline 

class TrainingPipeline:
    def __init__(self):
        self.training_pipeline_config=TrainingPipelineConfig()
        self.s3_sync=S3Sync()

    def start_data_ingestion(self):
        try:
            
            self.data_ingestion_config=DataIngestionConfig(self.training_pipeline_config)
            logging.info("start data ingestion")

            data_ingestion=DataIngestion(self.data_ingestion_config)
            data_ingestion_artifact=data_ingestion.initiate_data_ingestion()

            logging.info(f"data ingestion completed and artifact {data_ingestion_artifact}")

            return data_ingestion_artifact

        except Exception as e:
            raise NetworkSecurityException(e,sys)


    def start_data_validation(self,data_ingestion_artifact:DataIngestionArtifact):
            try:

                data_validation_config=DataValidationConfig(self.training_pipeline_config)
                logging.info("start data validation")
                data_validation=DataValidation(data_ingestion_artifact,data_validation_config)
                data_validation_artifact=data_validation.initaite_data_validation()
                logging.info(f"data validation ended and artifact {data_validation_artifact}")
                return data_validation_artifact
            except Exception as e:
                raise NetworkSecurityException(e,sys)


    def start_data_transformation(self,data_validation_artifact:DataValidationArtifact):
        try:
            
            data_transformation_config=DataTransformationConfig(self.training_pipeline_config)
            logging.info("start data transformation")

            data_tarnsformation=DataTransformation(data_transformation_config,data_validation_artifact)
            data_transformation_artifact=data_tarnsformation.initiate_data_tranformation()
            logging.info(f"data transformation ended and artifact {data_transformation_artifact}")
            return data_transformation_artifact

        except Exception as e:
            raise NetworkSecurityException(e,sys)

 

    def start_model_trainer(self,data_transformation_artifact:DataTransformationArtifact):
        try:
            logging.info("start model tarining")
            model_tariner_config=ModelTrainerConfig(self.training_pipeline_config)
            model_trainer=ModelTrainer(data_transformation_artifact,model_tariner_config)
            model_trainer_artifact=model_trainer.initiate_model_training()
            logging.info(f"model training completed and artifact {model_trainer_artifact}")
            return model_trainer_artifact

        except Exception as e:
            raise NetworkSecurityException(e,sys)
      ## local artifact is going to s3 bucket
    def sync_artifact_dir_to_s3(self):
        try:
            aws_bucket_url = f"s3://{TRAINING_BUCKET_NAME}/artifact/{self.training_pipeline_config.timestamp}"

            self.s3_sync.sync_folder_to_s3(
            folder=self.training_pipeline_config.artifact_dir,
            aws_bucket_url=aws_bucket_url
        )

        except Exception as e:
            raise NetworkSecurityException(e, sys)

    ## local final model is going to s3 bucket

    def sync_saved_model_dir_to_s3(self):
        try:
            aws_bucket_url = f"s3://{TRAINING_BUCKET_NAME}/final_model/{self.training_pipeline_config.timestamp}"

            self.s3_sync.sync_folder_to_s3(
            folder=self.training_pipeline_config.model_dir,
            aws_bucket_url=aws_bucket_url
        )

        except Exception as e:
            raise NetworkSecurityException(e, sys)

    def run_pipeline(self):
        try:
            data_ingestion_artifact=self.start_data_ingestion()
            data_validation_artifact=self.start_data_validation(data_ingestion_artifact)
            data_transformation_artifact=self.start_data_transformation(data_validation_artifact)
            model_trainer_artifact=self.start_model_trainer(data_transformation_artifact)

            self.sync_artifact_dir_to_s3()
            self.sync_saved_model_dir_to_s3()

            return model_trainer_artifact


        except Exception as e:
            raise NetworkSecurityException(e,sys)




