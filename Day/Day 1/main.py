import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt


# Data handling - Create X and y Dataset
root_data = "https://github.com/ageron/data/raw/main/"
lifesat_data = pd.read_csv(root_data+"lifesat/lifesat.csv")
X = lifesat_data[["GDP per capita (USD)"]].values
y = lifesat_data[["Life satisfaction"]].values

# show the data in graph
lifesat_data.plot(grid=True, kind="scatter",x="GDP per capita (USD)",y="Life satisfaction")
plt.show()
# create Model
model = LinearRegression()
model.fit(X,y)
new_data = [[37_655.2]]
print(model.predict(new_data))