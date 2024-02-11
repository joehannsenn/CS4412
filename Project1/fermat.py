import random


def prime_test(N, k):
	# This is main function, that is connected to the Test button. You don't need to touch it.
	return fermat(N,k), miller_rabin(N,k)


def mod_exp(x, y, N):   
	#Input: Two n−bit integers x and N, an integer exponent y
    #Output: x^y mod N
    #Order: O()

    #base case
    if y == 0: return 1

    #recursive case
    z = mod_exp(x, y//2, N)
    if y%2 == 0: return (z**2) % N
    else: return (x * (z**2)) % N
	

def fprobability(k):
    #Input: integer k (number of tests performed using Fermat's Primality test)  
    #Output: probability of a false 'prime' result
    return 1/(2**k)


def mprobability(k):
    #Input: integer k (number of tests performed using Miller-Rabin's Primality test)  
    #Output: probability of a false 'prime' result
    return 1/(4**k)


def fermat(N,k):
    #Input: integer N (for test primality)
    #Input: integer k (number of tests to perform using Fermat's Primality test)  
    #Output: 'prime' or 'composite'

    #generate k random ints
    a_list = gen_random_list(N, k)
    
    #test each a^(N-1) for a multiplicative inverse
    for a in a_list:
        if mod_exp(a, N-1, N) != 1:
            return 'composite'

    return 'prime'


def miller_rabin(N,k):
    #Input: integer N (for test primality)
    #Input: integer k (number of tests to perform using Miller-Rabin's Primality test)  
    #Output: 'prime' or 'composite'

    #generate k random ints
    a_list = gen_random_list(N, k)

    #test each a^(N-1) for a multiplicative inverse. a^(N-1) % N must = 1 or -1.
    for a in a_list:
        exponent = N-1

        while True: #test this a 
            result = mod_exp(a, exponent, N)
            
            if result == N-1: break

            elif result != 1 and result != N-1:
                return 'composite'
            
            #halve exponent if possible
            if exponent > 1 and exponent%2 == 0: exponent//=2
            else: break #test next a.

    return 'prime' #no evidence of composite found.

def gen_random_list(N, k):
    #Input: Upper bound N, list length k.
    #Output: List of k random ints between 2 and N-1, inclusive.

    a_list = []
    for i in range(k):
        a_list.append(random.randint(2, N-1))

    return a_list
