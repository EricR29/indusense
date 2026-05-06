import pandas as pd
from sqlalchemy.orm import Session
from database import engine, Machine, Operator, Incident, TemperatureReading, PressureReading
from datetime import datetime

def import_data():
    # 1. Création d'une session pour interagir avec la base
    with Session(engine) as session:
        print("--- Début de l'importation ---")

        # A. Import des Machines (si elles ne sont pas déjà là)
        # Note : Normalement gérées par votre SQL initial, mais on assure la cohérence
        # Ici on suppose que la table machine est déjà pré-remplie par votre script SQL.

        # B. Import des Opérateurs (depuis les incidents)
        print("Importation des opérateurs...")
        df_incidents = pd.read_csv('./dataset/releves_incidents_convertion.csv', sep='\t')
        
        # On extrait les couples uniques (badge, nom)
        operators = df_incidents[['operator_badge', 'operator_name']].drop_duplicates()
        for _, row in operators.iterrows():
            # On vérifie si l'opérateur existe déjà pour éviter les doublons
            exists = session.query(Operator).filter_by(operator_badge=row['operator_badge']).first()
            if not exists:
                new_op = Operator(
                    operator_badge=row['operator_badge'],
                    operator_name=row['operator_name']
                )
                session.add(new_op)
        session.commit()

        
        # C. Import des Incidents
        print("Importation des incidents...")
        for _, row in df_incidents.iterrows():
            new_incident = Incident(
                incident_id=row['incident_id'],
                timestamp=pd.to_datetime(row['timestamp']),
                severity=row['severity'],
                comment=row['comment'],
                shift=row['shift'],
                machine_id=row['machine_id'],
                operator_id=row['operator_badge']
            )
            session.add(new_incident)

        # D. Import des Températures
        print("Importation des relevés de température...")
        df_temp = pd.read_csv('./dataset/capteurs_temperature_convertion.csv', sep='\t')
        for _, row in df_temp.iterrows():
            new_temp = TemperatureReading(
                timestamp=pd.to_datetime(row['timestamp']),
                temperature_c=row['temperature_c'],
                machine_id=row['machine_id']
            )
            session.add(new_temp)

        # E. Import des Pressions
        print("Importation des relevés de pression...")
        df_press = pd.read_csv('./dataset/capteurs_pression_convertion.csv', sep='\t')
        for _, row in df_press.iterrows():
            new_press = PressureReading(
                timestamp=pd.to_datetime(row['timestamp']),
                pressure_bar=row['pressure_bar'],
                machine_id=row['machine_id']
            )
            session.add(new_press)

        # Validation finale
        session.commit()
        
        print("--- Importation terminée avec succès ! ---")


def main():
    import_data()


if __name__ == "__main__":
    main()
