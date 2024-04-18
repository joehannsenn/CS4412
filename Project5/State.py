from copy import deepcopy
import numpy
import math
from TSPClasses import City

class State:

	def __init__(self, matrix, bound:int, route):
		self.mat = deepcopy(matrix)
		self.lb:int = bound
		self.route = deepcopy(route)
		return

	def __lt__(self, other_state: "State"):
		return self.lb < other_state.lb
	
	def populate(self, cities):
		for from_city in cities:
			for to_city in cities:
				self.mat[from_city._index, to_city._index] = from_city.costTo(to_city)
		return

	def reduce(self):
		#iterate through rows. reduce if possible.
		for row in range(self.mat.shape[0]):
			row_min = min(self.mat[row,:])
			if row_min != math.inf:
				self.lb += row_min
				self.mat[row,:] -= row_min
		#iterate through columns. reduce if possible.
		for col in range(self.mat.shape[1]):
			col_min = min(self.mat[:,col])
			if col_min != math.inf:
				self.lb += col_min
				self.mat[:,col] -= col_min
		return
	
	def infinitize(self): 
		row_i = self.route[-2]._index
		col_i = self.route[-1]._index
		assert (self.mat[row_i, col_i] != math.inf)
		self.lb += self.mat[col_i, row_i]	#add value to lower_bound
		#infinitize from-row and to-column
		self.mat[row_i,:] = math.inf
		self.mat[:,col_i] = math.inf
		#infinitize backpointer
		self.mat[col_i, row_i] = math.inf
		self.reduce
		return
	
	def create_children(self, cities) -> list["State"]:
		kids = []
		for j in range(self.mat.shape[1]):
			if self.mat[self.route[-1]._index, j] == math.inf:
				child_city:City = cities[j]
				kids.append( self.create_child(child_city) )

		return kids
	
	def create_child(self, child_city):
		#add parent to route for child
		child_route = deepcopy(self.route)
		child_route.append(child_city)
		child = State( self.mat, self.lb, child_route )
		child.infinitize()
		return child
	
	def is_tour(self, ncities) -> bool:
		remaining = ncities - len(self.route)
		assert(remaining >= 0)
		return remaining == 0