import os
import sys
from networksecurity.entity.artifact_entity import DataTransformationArtifact,ModelTrainerArtifact
from networksecurity.entity.config_entity import ModelTrainerConfig
from networksecurity.utils.main_utils.utils import save_object,load_object,load_numpy_array_data,evaluate_models
from networksecurity.utils.ml_utils.metric.classification_metric import get_classification_score
from networksecurity.utils.ml_utils.model.estimator import NetworkModel

from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging



"""
models for classification 
"""
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier,
    AdaBoostClassifier
)

from sklearn.tree import DecisionTreeClassifier

from sklearn.linear_model import LogisticRegression

from sklearn.neighbors import KNeighborsClassifier


from sklearn.model_selection import GridSearchCV
import mlflow
import dagshub



class ModelTrainer:
    def __init__(self,data_transformation_artifact:DataTransformationArtifact, model_trainer_config:ModelTrainerConfig):
        try:
            self.data_transformation_artifact=data_transformation_artifact
            self.model_trainer_config=model_trainer_config

        except Exception as e:
            raise NetworkSecurityException(e,sys)


    def track_mlflow(self,best_model,classification_metric):
            try:
                dagshub.init(repo_owner='manasdeepthe29', repo_name='NetworkSecurity_project', mlflow=True)
                with mlflow.start_run():
                    f1_score=classification_metric.f1_score
                    precision_score=classification_metric.precision_score
                    recall_score=classification_metric.recall_score

                    mlflow.log_metric("f1_score",f1_score)
                    mlflow.log_metric("precision_score",precision_score)
                    mlflow.log_metric("recall_score",recall_score)
                    mlflow.sklearn.log_model(
                        sk_model=best_model,
                        artifact_path="model",
                        skops_trusted_types=["sklearn.tree._tree.Tree"]
                    )
                    
            except Exception as e:
                raise NetworkSecurityException(e,sys) 
    


    def train_model(self,X_train,Y_train,X_test,Y_test):
        models = {
            "Random Forest": RandomForestClassifier(verbose=1),
            "Decision Tree": DecisionTreeClassifier(),
            "Gradient Boosting": GradientBoostingClassifier(),
            "Logistic Regression": LogisticRegression(verbose=1),
            
            "K-Neighbour Classifier": KNeighborsClassifier(),
            
            "AdaBoost Classifier": AdaBoostClassifier(),
}
 

        params = {
            "Decision Tree": {
                    'criterion': ['gini', 'entropy', 'log_loss'],
                    # 'splitter': ['best', 'random'],
                    # 'max_features': ['sqrt', 'log2'],
                },
            
                "Random Forest": {
                    'n_estimators': [8, 16, 32, 64, 128, 256],
                    #'criterion': ['gini', 'entropy', 'log_loss'],
                },
            
                "Gradient Boosting": {
                    'learning_rate': [.1, .01, .05, .001],
                    'subsample': [0.6, 0.7, 0.75, 0.8, 0.85, 0.9],
                    'n_estimators': [8, 16, 32, 64, 128, 256],
                },
            
                "Logistic Regression": {
                   #'C': [0.1, 1, 10, 100],
                    #'solver': ['lbfgs', 'liblinear'],
                },
            
                "K-Neighbour Classifier": {
                    'n_neighbors': [5, 7, 9, 11],
                    # 'weights': ['uniform', 'distance'],
                    # 'algorithm': ['ball_tree', 'kd_tree', 'brute']
                },
            
                
                "AdaBoost Classifier": {
                    'learning_rate': [.1, .01, 0.5, .001],
                    'n_estimators': [8, 16, 32, 64, 128, 256],
                }
    
}
        model_report:dict=evaluate_models(X_train=X_train,Y_train=Y_train,X_test=X_test,Y_test=Y_test,models=models,param=params)

        best_model_score=max(sorted(model_report.values()))

        best_model_name=list(model_report.keys())[list(model_report.values()).index(best_model_score)]

        best_model=models[best_model_name]
        Y_train_pred=best_model.predict(X_train)
        Y_test_pred=best_model.predict(X_test)

        classification_train_metric=get_classification_score(Y_true=Y_train,Y_pred=Y_train_pred)

        ## TRack the experiment with mlflow
        self.track_mlflow(best_model,classification_train_metric)


        classification_test_metric=get_classification_score(Y_true=Y_test,Y_pred=Y_test_pred)

        self.track_mlflow(best_model,classification_test_metric)

        preprocesor_obj=load_object(self.data_transformation_artifact.transformed_object_file_path)

        model_path_dir=os.path.dirname(self.model_trainer_config.trained_model_file_path)

        os.makedirs(model_path_dir,exist_ok=True)

        Network_Model=NetworkModel(preprocesor_obj,best_model)

        save_object(self.model_trainer_config.trained_model_file_path,Network_Model)

        save_object("final_model/model.pkl",best_model)

        model_trainer_artifact=ModelTrainerArtifact(
                trained_model_file_path=self.model_trainer_config.trained_model_file_path,
                train_metric_artifact=classification_train_metric,
                test_metric_artifact=classification_test_metric


        )
        return model_trainer_artifact

        











    

    def initiate_model_training(self)->ModelTrainerArtifact:
        try:
            train_arr=load_numpy_array_data(self.data_transformation_artifact.transformed_train_file_path)
            test_arr=load_numpy_array_data(self.data_transformation_artifact.transformed_test_file_path)


            X_train = train_arr[:, :-1]
            Y_train = train_arr[:, -1]

            X_test = test_arr[:, :-1]
            Y_test = test_arr[:, -1]

            model=self.train_model(X_train,Y_train,X_test,Y_test)
            return model

        

        except Exception as e:
            raise NetworkSecurityException(e,sys)




        



