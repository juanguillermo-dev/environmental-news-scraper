import pandas as pd


# Divide un df en grupos de a lo más chunk_size = 50
def split_df(df:pd.DataFrame, chunk_size:int=50):
    n = len(df)
    chunk_amount = (n + chunk_size - 1) // chunk_size
    result = []
    for cur_chunk in range(chunk_amount):
        start_index = (cur_chunk) * 50 - 1
        # El mínimo es para que no se pase de la longitud del df
        end_index = min((cur_chunk + 1) * 50, n)
        result.append(df.iloc[start_index:end_index])
    return result


# Tomar únicamente el últmo chunk de chunk_sizve = 50
def take_last_chunk(df:pd.DataFrame, chunk_size:int=50):
    n = len(df)
    cur_chunk = (n // chunk_size) + 1
    start_index = (cur_chunk) * 50 - 1
    end_index = -1
    if n % 50 == 0:
        end_index = (cur_chunk + 1) * 50
    else:
        end_index = n
    return df.iloc[start_index:end_index], cur_chunk
