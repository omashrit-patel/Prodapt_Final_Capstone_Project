from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_timestamp, broadcast, sum as _sum, avg
from pyspark.sql.types import StructType, StructField, IntegerType, DoubleType, LongType
import sys

def create_session():
    return SparkSession.builder \
        .appName("TelecomNetworkIntelligence") \
        .config("spark.sql.broadcastTimeout", "36000") \
        .getOrCreate()

def load(spark):
    schema = StructType([
        StructField("SquareId", IntegerType(), True),
        StructField("TimeInterval", LongType(), True),
        StructField("Call_Count", IntegerType(), True),
        StructField("SMS_Count", IntegerType(), True),
        StructField("Internet_Usage", DoubleType(), True)
    ])
    
    import os
    raw_dir = "C:/Users/Admin/Desktop/Capstone/data/raw"
    files = [os.path.join(raw_dir, f) for f in os.listdir(raw_dir) if f.startswith("telecom_activity_") and f.endswith(".csv")]
    if not files:
        print("No raw files found.")
        return spark.createDataFrame([], schema=schema)
    
    # Pass list of files to avoid SparkHadoopUtil.globPath crashing on Windows without winutils
    # But Windows file URLs need file:/// prefix for spark
    files = ["file:///" + f.replace("\\", "/") for f in files]
    df = spark.read.csv(files, schema=schema, header=True)
    print(f"Loaded {df.count()} records from raw dataset.")
    return df

def clean(df):
    # Rename columns to snake_case
    df = df.withColumnRenamed("SquareId", "grid_id") \
           .withColumnRenamed("TimeInterval", "time_interval") \
           .withColumnRenamed("Call_Count", "call_count") \
           .withColumnRenamed("SMS_Count", "sms_count") \
           .withColumnRenamed("Internet_Usage", "internet_usage")
    
    # Cast timestamp from ms to timestamp
    df = df.withColumn("timestamp", to_timestamp(col("time_interval") / 1000))
    
    # Filter invalid rows
    df = df.filter((col("internet_usage") >= 0) & (col("call_count").isNotNull()))
    
    return df

def enrich(spark, df):
    # Load region mapping
    region_mapping_path = "C:/Users/Admin/Desktop/Capstone/data/raw/region_mapping.csv"
    region_df = spark.read.csv(region_mapping_path, header=True, inferSchema=True)
    
    # Broadcast join because region_mapping is small and easily fits in memory
    df_enriched = df.join(broadcast(region_df), on="grid_id", how="left")
    
    # Optimization: Cache the main dataframe as it will be used for multiple aggregations
    df_enriched.cache()
    
    return df_enriched

def aggregate(df):
    from pyspark.sql.functions import hour, date_format
    
    df = df.withColumn("hour", hour("timestamp"))
    df = df.withColumn("date", date_format("timestamp", "yyyy-MM-dd"))
    
    # Repartition by date for optimal aggregation grouping
    df = df.repartition("date")
    
    # Calls per hour (across all regions)
    calls_per_hour = df.groupBy("hour").agg(_sum("call_count").alias("total_calls"))
    
    # SMS per region per day
    sms_per_region_day = df.groupBy("region_name", "date").agg(_sum("sms_count").alias("total_sms"))
    
    # Internet usage per day
    internet_per_day = df.groupBy("date").agg(_sum("internet_usage").alias("total_internet_mb"))
    
    # Top 5 peak usage hours
    df_peak = df.withColumn("total_activity", col("call_count") + col("sms_count") + col("internet_usage"))
    top_peak_hours = df.groupBy("hour").agg(_sum("total_activity").alias("total_activity")) \
                       .orderBy(col("total_activity").desc()) \
                       .limit(5)
                       
    # Capture explain plan
    print("Execution plan for top peak hours:")
    top_peak_hours.explain()
    
    return {
        "calls_per_hour": calls_per_hour,
        "sms_per_region_day": sms_per_region_day,
        "internet_per_day": internet_per_day,
        "top_peak_hours": top_peak_hours
    }

def write(df, summary):
    from pyspark.sql.functions import date_format
    
    # Add date partition column
    df = df.withColumn("date", date_format("timestamp", "yyyy-MM-dd"))
    
    # Write processed output
    df.write.mode("overwrite").partitionBy("date").parquet("C:/Users/Admin/Desktop/Capstone/data/processed/usage")
    
    # Write summary
    for name, sum_df in summary.items():
        sum_df.write.mode("overwrite").parquet(f"C:/Users/Admin/Desktop/Capstone/data/processed/summary/{name}")
        
def main():
    spark = create_session()
    
    try:
        df = load(spark)
        df_clean = clean(df)
        df_enriched = enrich(spark, df_clean)
        summary = aggregate(df_enriched)
        write(df_enriched, summary)
        print("Pipeline finished successfully.")
    except Exception as e:
        print(f"Error in pipeline: {e}")
        sys.exit(1)
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
