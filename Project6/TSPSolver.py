#!/usr/bin/python3

from which_pyqt import PYQT_VER
if PYQT_VER == 'PYQT5':
	from PyQt5.QtCore import QLineF, QPointF
elif PYQT_VER == 'PYQT4':
	from PyQt4.QtCore import QLineF, QPointF
else:
	raise Exception('Unsupported Version of PyQt: {}'.format(PYQT_VER))


import time
import numpy as np
from TSPClasses import *
import heapq
import itertools
import copy
#from State import State


class TSPSolver:
	def __init__( self, gui_view ):
		self._scenario = None

	def setupWithScenario( self, scenario ):
		self._scenario = scenario


	''' <summary>
		This is the entry point for the default solver
		which just finds a valid random tour.  Note this could be used to find your
		initial BSSF.
		</summary>
		<returns>results dictionary for GUI that contains three ints: cost of solution, 
		time spent to find solution, number of permutations tried during search, the 
		solution found, and three null values for fields not used for this 
		algorithm</returns> 
	'''
	
	def defaultRandomTour( self, time_allowance=60.0 ):
		results = {}
		cities = self._scenario.getCities()
		ncities = len(cities)
		foundTour = False
		count = 0
		bssf = None
		start_time = time.time()
		while not foundTour and time.time()-start_time < time_allowance:
			# create a random permutation
			perm = np.random.permutation( ncities )
			route = []
			# Now build the route using the random permutation
			for i in range( ncities ):
				route.append( cities[ perm[i] ] )
			bssf = TSPSolution(route)
			count += 1
			if bssf.cost < np.inf:
				# Found a valid route
				foundTour = True
		end_time = time.time()
		results['cost'] = bssf.cost if foundTour else math.inf
		results['time'] = end_time - start_time
		results['count'] = count
		results['soln'] = bssf
		results['max'] = None
		results['total'] = None
		results['pruned'] = None
		return results


	''' <summary>
		This is the entry point for the greedy solver, which you must implement for 
		the group project (but it is probably a good idea to just do it for the branch-and
		bound project as a way to get your feet wet).  Note this could be used to find your
		initial BSSF.
		</summary>
		<returns>results dictionary for GUI that contains three ints: cost of best solution, 
		time spent to find best solution, total number of solutions found, the best
		solution found, and three null values for fields not used for this 
		algorithm</returns> 
	'''

	def greedy( self, time_allowance=60.0 ):	#verified for Easy & Medium diff
		#(adapted from defaultRandomTour)
		start_time = time.time()
		cities = self._scenario.getCities()
		bssf = None
		solns_found = 0
		found_tour = False

		timeout_flag = False
		#Pick a starting city:
		for starting_city in cities:
			#check timeout
			if timeout_flag: break

			current_city = starting_city
			#keep track of unvisited cities
			unvisited_cities = [city for city in cities]
			unvisited_cities.remove(starting_city)
			route = [starting_city]
			while not len(unvisited_cities) <= 0 and not timeout_flag:
				#check timeout
				timeout_flag = (time.time() - start_time) >= time_allowance

				#find the shortest-path unvisited city.
				min_cost_neighbor = min(unvisited_cities, key= lambda c: current_city.costTo(c))	#verify

				#check for reachable and unvisited cities
				if current_city.costTo(min_cost_neighbor) != math.inf:
					current_city = min_cost_neighbor
					unvisited_cities.remove(current_city)
					route.append(current_city)
				else:	#Case: Dead-end or found_tour
					break	
					
			#check if found_tour
			if len(unvisited_cities) == 0: 
				bssf:TSPSolution = TSPSolution(route)	#??? see TODO #3 in assignment
				solns_found += 1
				found_tour = True

		end_time = time.time()		

		results = {}
		results['cost'] = bssf.cost if found_tour else math.inf	#cost of best solution
		results['time'] = end_time - start_time					#time spent to find best solution
		results['count'] = solns_found							#total number of solutions found
		results['soln'] = bssf									#the best TSPSolution found
		results['max'] = None									#(not used)
		results['total'] = None
		results['pruned'] = None
		return results
	
	''' <summary>
		This is the entry point for the branch-and-bound algorithm that you will implement
		</summary>
		<returns>results dictionary for GUI that contains three ints: cost of best solution, 
		time spent to find best solution, total number solutions found during search (does
		not include the initial BSSF), the best solution found, and three more ints: 
		max queue size, total number of states created, and number of pruned states.</returns> 
	'''

	def branchAndBound( self, time_allowance=60.0 )-> dict:
		self.bssf:int = self.defaultRandomTour()['soln'].cost
		self.route:list[int] = []
		self.solutionsFound = 0
		self.maxHeapSize = 0
		self.statesCreated = 0
		self.prunedStates = 0
		self.timelimit = time_allowance
		bound = 0
		#initialization
		tmp_cities = self._scenario.getCities() #pointer
		unvisitedCol:list[int] = []
		unvisitedRow:list[int] = []
		for i in range(0, len(tmp_cities)): #copy the cities that have not been visited yet for the rows and the columns
			unvisitedCol.append(i)
			unvisitedRow.append(i)

		costMatrix = self.createCostMatrix()	
		bound = self.adjustMinRow(costMatrix, bound, unvisitedCol, unvisitedRow) #find the min for the cols and rows
		bound = self.adjustMinCol(costMatrix, bound, unvisitedCol, unvisitedRow)
	
		current_city:int = 0

		route:list[int] = [current_city]
		self.t1 = time.time() #recursively visit all descendents from the root
		#worst case it recursively calls (n-1)! times
		self.visitChildren(copy.deepcopy(costMatrix), copy.deepcopy(unvisitedCol), copy.deepcopy(unvisitedRow), current_city, route, bound) #O(n^3) each call
		t2 = time.time()

		true_route:list[City] = []
		
		for i in range(0, len(self.route)-1):
			true_route.append(tmp_cities[self.route[i]])

		results = {}
		bssf = TSPSolution(true_route)
		results['cost'] = bssf.cost
		results['time'] = t2 - self.t1
		results['count'] = self.solutionsFound
		results['soln'] = bssf
		results['max'] = self.maxHeapSize
		results['total'] = self.statesCreated
		results['pruned'] = self.prunedStates

		return results
		# Time Complexity: 8+1+2+n*2+n^2+n^2+1+1+1+(n-1)!*n^3+1+1+n+9+1 = 24 + 2n + 2n^2 + n^3*(n-1)! + n 
		#				   = n^3*(n-1)! + 2n^2 + 3n + 24 => O(n^3*(n-1)!)
		# Space Compexity: n^2 + 2n + n^2*(n-1)! + n => n^2(n-1)! + n^2 + 3n = O(n^2*(n-1)!)


	def visitChildren(self, costMatrix:list[list[int]], unvisitedCol:list[int], unvisitedRow:list[int], current_city:int, route:list[int], bound:int):
		"""Recursively visits the children of each node.  Calculates the bound for those children and chooses which one is the lowest first."""
		if time.time() - self.t1 > self.timelimit: return
		if bound > self.bssf:
			self.prunedStates += 1 
			return
		if len(unvisitedCol) <= 0: 
			self.bssf = bound
			self.route = route
			self.solutionsFound += 1
			return
		#Create heap, decide which to follow
		heap:list[list] = []
		for i in range(0, len(unvisitedCol)):
			if time.time() - self.t1 > self.timelimit: return
			if costMatrix[current_city][unvisitedCol[i]] != math.inf:
				self.statesCreated += 1
				tmp_costMatrix = copy.deepcopy(costMatrix)

				self.costMatrixToAndFrom(tmp_costMatrix, current_city, unvisitedCol[i])

				tmp_unvisitedCol = copy.deepcopy(unvisitedCol) #save the current state for the next recursive call when the algorithm returns
				tmp_unvisitedCol.pop(i)
				tmp_unvisitedRow = copy.deepcopy(unvisitedRow)
				tmp_unvisitedRow.remove(current_city) 

				tmp_bound:int = bound + costMatrix[current_city][unvisitedCol[i]]
				tmp_bound = self.adjustMinRow(tmp_costMatrix, tmp_bound, tmp_unvisitedCol, tmp_unvisitedRow) #find min in rows
				tmp_bound = self.adjustMinCol(tmp_costMatrix, tmp_bound, tmp_unvisitedCol, tmp_unvisitedRow) #find min in cols

				if math.isnan(tmp_bound) == True or tmp_bound == math.inf: continue #only add it if it is valid
				tmp_currentCity = unvisitedCol[i]
				tmp_route = copy.deepcopy(route)
				tmp_route.append(tmp_currentCity)
				heap.append([tmp_bound, tmp_costMatrix, tmp_unvisitedCol, tmp_unvisitedRow, tmp_currentCity, tmp_route]) 
				#bound = 0, costmatrix = 1, unvisitedCol = 2, unvisitedRow = 3, currentCity = 4, route = 5

		heapq.heapify(heap)

		if len(heap) > self.maxHeapSize: #keep track of the maximum size of the heap
			self.maxHeapSize = len(heap)

		while len(heap) != 0: #run until the heap is empty
			tmp_state:list[int, list[list[int]], list[int], int, list[int]] = heap.pop(0)
			self.visitChildren(tmp_state[1], tmp_state[2], tmp_state[3], tmp_state[4], tmp_state[5], tmp_state[0])
		#Time Complexity: 10+1+n*(4+1+1+n^2+2n+n+1+n+n+1+n^2+n^2+2+1+n+1+1)+n+2+n^2 = 11+n*(13+3n*2+6n)+n+2+n*2 = 13+13n+3n^3+6n^2+n+n*2
		#				  = 3n^3 + 7n^2 + 14n + 13 => O(n^3)
		#Space Complexity: Each list needed is duplicated on each call.  The heap also duplicates those lists.abs
		# 				  => 2(n*2 + n + n + 1 + 1 + 1 + n) = 2n*2 + 6n + 6 => O(n*2)


	def costMatrixToAndFrom(self, costMatrix:list[list[int]], from_:int, to:int):
		"""Modify the current row and column to be infinite."""
		costMatrix[to][from_] = math.inf

		for i in range(0, len(costMatrix[from_])): #O(n)
			costMatrix[from_][i] = math.inf

		for j in range(0, len(costMatrix)): #O(n)
			costMatrix[j][to] = math.inf
		#Time Complexity: 1 + n(1) + n(1) = 2n + 1 => O(n)
		#Space Complexity: O(1) The original cost matrix is referenced here.  Nothing else is created


	def createCostMatrix(self):
		"""Initialize the cost matrix with the starting edge weights."""
		cities:list[City] = self._scenario.getCities() #pointer
		costMatrix:list[list[int]] = [[math.inf] * len(cities) for n in range(0,len(cities))] #O(n^2)

		for i in range(0, len(cities)): 
			for j in range(0, len(cities)): 
				if i == j: continue 
				costMatrix[i][j] = cities[i].costTo(cities[j]) 

		return costMatrix
		#Time Complexity: 1 + n^2 + n*(n*(1))+1 = 2 + n^2 + n^2 = 2n^2 + 2 => O(n^2)
		#Space Complexity: O(n^2)  Largest thing created is an nxn matrix

	def adjustMinRow(self, costMatrix:list[list[int]], bound:int, unvisitedCol:list[int], unvisitedRow:list[int])->int:
		"""Find the minimum value in each row and subtract that value from each entry."""
		minEntry:int = 0
		currentEntry:int = 0
		for i in range(0, len(unvisitedRow)): #unvisited row tracks what has been changed to infinity,
			minEntry = costMatrix[unvisitedRow[i]][unvisitedCol[0]]
			currentEntry = minEntry
			for j in range(1, len(unvisitedCol)): #same goes for unvisited col
				currentEntry = costMatrix[unvisitedRow[i]][unvisitedCol[j]]
				if currentEntry < minEntry: #find minimum row entry
					minEntry = currentEntry

			for k in range(0, len(unvisitedCol)):
				costMatrix[unvisitedRow[i]][unvisitedCol[k]] -= minEntry #update row

			bound += minEntry #adjust bound

		return bound
		#Time Complexity: 1+1+n*(1+1+n*(1+1+1)+n+1+1)+1 = 3 + n*(2+3n+n+2) = 3 + 2n + 4n^2 + 2n
		#				  = 4n^2 + 4n + 3 => O(n^2)
		#Space Complexity: 1+1+2+2 => O(1)

	def adjustMinCol(self, costMatrix:list[list[int]], bound:int, unvisitedCol:list[int], unvisitedRow:list[int])->int:
		"""Find the minimum values in each column and subtract that from each entry."""
		minEntry:int = 0
		currentEntry:int = 0
		for i in range(0, len(unvisitedCol)):
			minEntry = costMatrix[unvisitedRow[0]][unvisitedCol[i]]
			currentEntry = minEntry
			for j in range(1, len(unvisitedRow)):
				currentEntry = costMatrix[unvisitedRow[j]][unvisitedCol[i]]
				if currentEntry < minEntry: #find minimum col entry
					minEntry = currentEntry

			for k in range(0, len(unvisitedRow)):
				costMatrix[unvisitedRow[k]][unvisitedCol[i]] -= minEntry #update col

			bound += minEntry #adjust bound

		return bound
		#Time Complexity: O(n^2) it is the same as the previous just modifying columns instead
		#Space Complexity: O(1)


	''' <summary>
		This is the entry point for the algorithm you'll write for your group project.
		</summary>
		<returns>results dictionary for GUI that contains three ints: cost of best solution, 
		time spent to find best solution, total number of solutions found during search, the 
		best solution found.  You may use the other three field however you like.
		algorithm</returns> 
	'''
		
	def createCostMatrix2(self):
		"""Initialize the cost matrix with the starting edge weights."""
		cities:list[City] = self._scenario.getCities() #pointer
		costMatrix:list[list[int]] = [[math.inf] * len(cities) for n in range(0,len(cities))] #O(n^2)

		for i in range(0, len(cities)): 
			for j in range(0, len(cities)): 
				if i == j: 
					costMatrix[i][j] = 0
					continue
				costMatrix[i][j] = cities[i].costTo(cities[j]) 

		return costMatrix
		#Time Complexity: 1 + n^2 + n*(n*(1))+1 = 2 + n^2 + n^2 = 2n^2 + 2 => O(n^2)
		#Space Complexity: O(n^2)  Largest thing created is an nxn matrix


	def findMin(self, subsetTable:list[list], subset:list[int], costMatrix:list[list[int]], j:int, subsetDict:dict, k:int):
		"""Finds the minimum cost from the previous subsets plus the cost."""
		cost_vals:int = []
		if len(subset) <= 0: 
			self.subsetTable_copy[k][j+1] = 0
			return costMatrix[0][j]

		for i in range(0, len(subset)):
			cost_vals.append(subsetTable[subsetDict[tuple(subset)]][subset[i]+1] + costMatrix[subset[i]][j])

		min_val = cost_vals[0]
		min_index = 0
		for i in range(1, len(cost_vals)):
			current_val = cost_vals[i]
			if current_val < min_val:
				min_index = i
				min_val = current_val

		self.subsetTable_copy[k][j+1] = subset[min_index]
		return min_val



	def constructPath(self, subsetDict:dict, backpointers:list[list], subset:list[int], start:int)->list[City]:
		"""Construct a path based off of the backpointers."""
		tmp_cities = self._scenario.getCities() #pointer
		path = [start]
		jump_to = start
		remove = jump_to
		while len(subset) > 0:
			remove = jump_to
			jump_to:int = backpointers[subsetDict[tuple(subset)]][jump_to+1]
			subset.remove(remove)
			path.append(jump_to)
			remove = jump_to
			
		true_route = []
		path = path[::-1]
		for i in range(0, len(path)):
			true_route.append(tmp_cities[path[i]])

		return true_route

			
	def failedReturn(self):
		t2 = time.time()
		true_route = self._scenario.getCities()
		results = {}
		bssf = TSPSolution(true_route)
		results['cost'] = bssf.cost
		results['time'] = t2 - self.t1
		results['count'] = 0
		results['soln'] = bssf
		results['max'] = None
		results['total'] = None
		results['pruned'] = None

		return results
		
		

	def fancy( self,time_allowance=60.0 ):
		"""Dynamic programming algorithm to solve TSP (Held–Karp algorithm)"""
		cities:list[City] = self._scenario.getCities() #pointer
		city_indices = []
		costMatrix: list[list] = self.createCostMatrix2()
		subsetDict: dict = {}

		for i in range(1, len(cities)):
			city_indices.append(i)

		self.t1 = time.time()
		all_subsets = []
		for r in range(len(city_indices)+1): #generate all possible subsets beforehand
			if time.time() - self.t1 > time_allowance: return self.failedReturn()
			all_subsets.extend(list(itertools.combinations(city_indices, r)))

		all_subsets = [list(subset) for subset in all_subsets]  # Convert tuples to lists
		

		subsetTable:list[list[int]] = [[math.inf] * (len(cities)+1) for n in range(0,len(all_subsets))] #initialize subsetTable

		for i in range(0, len(all_subsets)):
			subsetTable[i][0] = all_subsets[i]
			subsetDict[tuple(subsetTable[i][0])] = i #keep track of the subsets location using a tuple as a key

		subsetTable[0][1] = 0

		subsetDict[subsetTable[0][1]] = 0
		self.subsetTable_copy = copy.deepcopy(subsetTable)

		

		for i in range(1, len(subsetTable)): #iterate through all subsets
			for j in range(0, len(subsetTable[i][0])):
				if time.time() - self.t1 > time_allowance: return self.failedReturn()
				subset_copy:list[int] = copy.deepcopy(subsetTable[i][0])
				subset_copy.remove(subset_copy[j])
				subsetTable[i][subsetTable[i][0][j]+1] = self.findMin(subsetTable, subset_copy, costMatrix, subsetTable[i][0][j], subsetDict,i)

		t2 = time.time()

		#get the final cost back to the start
		last_subset:list[int] = self.subsetTable_copy[len(self.subsetTable_copy)-1][0]
		min_val:int = subsetTable[-1][last_subset[0]+1] + costMatrix[last_subset[0]][0]
		min_index = 0
		k:int = -1
		for i in range(1, len(last_subset)):
			current_val:int = subsetTable[-1][last_subset[i]+1] + costMatrix[last_subset[i]][0]
			if current_val < min_val:
				min_index = last_subset[i]
				min_val = current_val

		true_route = self.constructPath(subsetDict, self.subsetTable_copy, last_subset, min_index)

		results = {}
		bssf = TSPSolution(true_route)
		results['cost'] = bssf.cost
		results['time'] = t2 - self.t1
		results['count'] = 1
		results['soln'] = bssf
		results['max'] = None
		results['total'] = None
		results['pruned'] = None

		return results