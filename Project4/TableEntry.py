

class CostPrev:

	def __init__(self, cost: int, prev, i_pos:int, j_pos:int):
		assert( isinstance(prev, CostPrev) or prev == None )
		self.cost = cost
		self.prev = prev	#pointer to other CostPrev instance
		self.i = i_pos
		self.j = j_pos
		return