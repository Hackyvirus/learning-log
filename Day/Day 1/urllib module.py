from urllib import response
from urllib.request import Request, urlopen
from urllib.error import URLError,HTTPError
from urllib.parse import urlparse, urlencode, urljoin, quote

url = "https://github.com/ageron/data/raw/main/lifesat/lifesat.csv"
# request.urlretrieve(url,"temp.csv")

# with request.urlopen(url,timeout=10) as response:
#     print(response.status)
#     print(response.read().decode("utf-8"))

# u = urlparse("https://google.com/search?q=cricket&page=2")
# print(u.path)
# print(u.scheme)
# print(u.netloc)
# print(u.query)
#
# print(urlencode({"test": "a","day":"Monday"},))
# print(quote("sushant atram"))
# print(urljoin("https://adfa.com","asdfa"))

req = Request(url,headers={"User-Agent":"Mozilla/5.0"})

try:
    with urlopen(req,timeout=10) as response:
        print(response.status)
        data = response.read()
        print(data)
except HTTPError as e:
    print("Server error",e.code )
except URLError as e:
    print("Wrong URL",e.reason)