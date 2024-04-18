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
from State import State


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
				bssf = TSPSolution(route)	#??? see TODO #3 in assignment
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
		
	def branchAndBound( self, time_allowance=60.0 ):
		#SETUP RESULTS VARIABLES
		bssf = self.defaultRandomTour(time_allowance/2)['soln']
		bssf_update_c = 0
		start_time = time.time()
		solns_found = 0
		cities = self._scenario.getCities()
		ncities = len(cities)
		found_tour = False

		#CREATE INITIAL STATE
		cost_matrix = np.full((ncities,ncities), math.inf)
		start_city = cities[0]
		start_state = State(cost_matrix, 0, [start_city] )
		#fill cost matrix with appropriate edge costs
		start_state.populate(cities)
		#reduce initial matrix
		start_state.reduce()

		#CREATE PRIORITY QUEUE
		queue:list[State] = [start_state]
		max_queue_size = 0
		created_c = 0
		pruned_c = 0

		#BEGIN ALGORITHM
		timeout_flag = False
		while not timeout_flag and len(queue) != 0:
			#check for timeout
			timeout_flag = (time.time() - start_time) >= time_allowance
			
			#pop the next State from the Queue
			current_state:State = heapq.heappop(queue)
   
			#create its' children
			kids = current_state.create_children(cities)
			created_c += len(kids)
			#deal with children 
			for child in kids:
				if child.lb > bssf.cost: #prune case		#feed the children to the fire
					pruned_c += 1
					kids.remove(child)
					del child		#VERIFY THIS!!!
				else:	#queue case
					#check for tour
					if child.is_tour(ncities): 	#child is tour!
						#check if tour is better than bssf
						new_tour = TSPSolution(child.route)
						if new_tour.cost < bssf.cost:
							bssf = new_tour
							bssf_update_c += 1
					else:	#child is not tour :(
						heapq.heappush(queue, child)

			#check max_queue_size
			if len(queue) > max_queue_size: max_queue_size = len(queue)

		print("BSSF updates: ", bssf_update_c)
		#END ALGORITHM
		end_time = time.time()	
		results = {}
		results['cost'] = bssf.cost if found_tour else math.inf	#cost of best solution
		results['time'] = end_time - start_time					#time spent to find best solution
		results['count'] = solns_found							#total number of solutions found
		results['soln'] = bssf									#the best solution found
		results['max'] = max_queue_size							#max queue size
		results['total'] = 	created_c							#total number of states created
		results['pruned'] = pruned_c							#number of pruned states
		return results

	''' <summary>
		This is the entry point for the algorithm you'll write for your group project.
		</summary>
		<returns>results dictionary for GUI that contains three ints: cost of best solution, 
		time spent to find best solution, total number of solutions found during search, the 
		best solution found.  You may use the other three field however you like.
		algorithm</returns> 
	'''
		
	def fancy( self,time_allowance=60.0 ):
		pass
		



