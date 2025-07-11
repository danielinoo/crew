from sqlalchemy.sql.expression import and_
#and_ --> serve per cpmbinare più condizioni con and logico

#Dizionario che mappa comandi testuali a metodi speciali Python per le operazioni di confronto su colonne SQLAlchemy
SQLALCHEMY_QUERY_MAPPER = {
    "eq": "__eq__",
    "ne": "__ne__",
    "lt": "__lt__",
    "lte": "__le__",
    "gt": "__gt__",
    "gte": "__ge__",
}

#model_class: il modello SQLAlchemy da cui prendere gli attributi (es. User).
#search_option_dict: un dizionario con i parametri di ricerca (es. {"email": "test", "password": "123"}
def dict_to_sqlalchemy_filter_options(model_class, search_option_dict):

    #lista di tutti i filtri SQLAlchemy con una sua copia
    sql_alchemy_filter_options = []
    copied_dict = search_option_dict.copy()
    
    #cerca l’attributo corrispondente nel modello ed estrae il valore ( option_from_dict = copied_dict.pop(key)

    for key in search_option_dict:
        attr = getattr(model_class, key, None)
        if attr is None:
            continue
        option_from_dict = copied_dict.pop(key)

        #controlli in base al tipo
        if type(option_from_dict) in [int, float]:
            sql_alchemy_filter_options.append(attr == option_from_dict)
        elif type(option_from_dict) in [str]:
            sql_alchemy_filter_options.append(attr.like("%" + option_from_dict + "%"))
        elif type(option_from_dict) in [bool]:
            sql_alchemy_filter_options.append(attr.is_(option_from_dict))

    #Analizza solo le chiavi con doppio underscore (__), che indicano un operatore (es. attributo__gt → attributo >).
    for custom_option in copied_dict:
        if "__" not in custom_option:
            continue

        #divide le chiavi in due parti: la chiave(nome campo) e l'operatore(gt)
        key, command = custom_option.split("__")  
        
        #Controlla che key sia un attributo valido del modello
        attr = getattr(model_class, key, None) 
        if attr is None:
            continue

        #estrae valore associato al filtro
        option_from_dict = copied_dict[custom_option]

        #gestione comandi:  IN
        if command == "in":
            sql_alchemy_filter_options.append(attr.in_([option.strip() for option in option_from_dict.split(",")]))
        
        #gestione comandi: IN(...)
        elif command in SQLALCHEMY_QUERY_MAPPER.keys():
            sql_alchemy_filter_options.append(getattr(attr, SQLALCHEMY_QUERY_MAPPER[command])(option_from_dict))
        
        #gestione comandi: ISNULL
        elif command == "isnull":
            bool_command = "__eq__" if option_from_dict else "__ne__"
            sql_alchemy_filter_options.append(getattr(attr, bool_command)(None))

    #Combina tutte le condizioni con AND
    return and_(True, *sql_alchemy_filter_options)