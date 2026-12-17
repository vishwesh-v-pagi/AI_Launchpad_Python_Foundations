quantity = -11
case=0
if(quantity > 100):
    case=1
elif(quantity > 50):
    case=2
else:
    case=3

match (case):
    case 1:
        print("You are eligible for free shipping")
        
    case 2:
        print("You are eligible for discounted shipping")
        
    case 3:
        print("You are not eligible for free shipping")
        
