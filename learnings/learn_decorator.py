def my_decorator(hello):
    def wrapper():
        print("***")
        hello()
        print("***")
    return wrapper

@my_decorator
def hello():
    print("Hello")

hello()

