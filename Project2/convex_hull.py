from which_pyqt import PYQT_VER
if PYQT_VER == 'PYQT5':
	from PyQt5.QtCore import QLineF, QPointF, QObject
elif PYQT_VER == 'PYQT4':
	from PyQt4.QtCore import QLineF, QPointF, QObject
else:
	raise Exception('Unsupported Version of PyQt: {}'.format(PYQT_VER))


import time
import inspect

# Some global color constants that might be useful
RED = (255,0,0)
GREEN = (0,255,0)
BLUE = (0,0,255)
BLACK = (0,0,0)
WHITE = (255,255,255)

# Global variable that controls the speed of the recursion automation, in seconds
PAUSE = 0.25

debug = False
display = False
verbose = False


#IN PROGRESS: complete class
class ConvexHullSolver(QObject):

# Class constructor
	def __init__( self):
		super().__init__()
		self.pause = False #Default: False

		#added by JOEHANNSENN, to be used for if verbose: printing
		self.left_hull = []
		self.right_hull = []
		self.upper_tangent = QLineF(0, 0, 0, 0)
		self.lower_tangent = QLineF(0, 0, 0, 0)
		
# Some helper methods that make calls to the GUI, allowing us to send updates
# to be displayed.

	def showTangent(self, line:QLineF, color):
		self.view.addLines(line,color)
		if self.pause:
			time.sleep(PAUSE)

	def eraseTangent(self, line:QLineF):
		self.view.clearLines(line)

	def blinkTangent(self,line:QLineF,color):
		self.showTangent(line,color)
		self.eraseTangent(line)

	def showHull(self, polygon:list[QLineF], color):
		self.view.addLines(polygon,color)
		if self.pause:
			time.sleep(PAUSE)
		
	def eraseHull(self,polygon:list[QLineF]):
		self.view.clearLines(polygon)
		
	def showText(self,text):
		self.view.displayStatusText(text)

# Some (theoretically) better helper methods 
	def updateLeftHull(self, polygon:list, color):
		if not display: return
		assert(type(polygon[0]) == QLineF)
		self.eraseHull(self.left_hull)
		self.left_hull = polygon
		self.showHull(self.left_hull, color)

	def updateRightHull(self, polygon:list, color):
		if not display: return
		assert(type(polygon[0]) == QLineF)
		self.eraseHull(self.right_hull)
		self.right_hull = polygon
		self.showHull(self.right_hull, color)

	def updateUpperTangent(self, line:QLineF, color):
		if not display: return
		#if verbose: print("line type: ", type(line))	#debug
		#assert(type(line) == type(QLineF))
		self.eraseTangent(self.upper_tangent)
		self.upper_tangent = line
		self.showTangent([self.upper_tangent], color)

	def updateLowerTangent(self, line:QLineF, color):
		if not display: return
		#assert(type(line) == type(QLineF))
		self.eraseTangent(self.lower_tangent)
		self.lower_tangent = line
		self.showTangent([self.lower_tangent], color)
	

# This is the method that gets called by the GUI and actually executes
# the finding of the hull
	def compute_hull( self, points, pause, view ):
		#if debug: if verbose: print(f"{self.__class__.__name__}.{inspect.currentframe().f_code.co_name} called.") #debug
		self.pause = pause
		self.view = view
		assert( type(points) == list and type(points[0]) == QPointF )

		t1 = time.time()

		# DONE: SORT THE POINTS BY INCREASING X-VALUE
		points = sorted(points, key=lambda point: point.x())

		t2 = time.time()
		t3 = time.time()
		# dummy polygon of the first 3 unsorted points: polygon = [QLineF(points[i],points[(i+1)%3]) for i in range(3)]
		
		#DONE: call my DIVIDE-AND-CONQUER CONVEX HULL SOLVER

		hull = self.find_convex_hull(points)
		if verbose: print("complete hull:\n", hull)
		polygon = self.points_to_polygon(hull)
		if verbose: print("complete polygon:\n", polygon)

		t4 = time.time()

		# when passing lines to the display, pass a list of QLineF objects.  Each QLineF
		# object can be created with two QPointF objects corresponding to the endpoints
		self.showHull(polygon, BLUE)
		self.showText('Time Elapsed (Convex Hull): {:3.3f} sec'.format(t4-t3))

# FUNCTIONS BY JOEHANNSENN
	#all lists are assumed to be in clockwise order, for simplicity

	def points_to_polygon(self, points:list) -> list: #seems to work correctly
		'''converts a list of points into a list of lines (aka a polygon).'''
		if verbose: print("points recieved: \n", points)
		n = len(points)
		polygon = []
		#polygon = [QLineF(points[i].x(), points[i].y(), points[self.next(i, n)].x(), points[self.next(i, n)].y()) for i in range(n)]
		for i in range(n):
			polygon.append(QLineF(points[i], points[self.next(i, n)]))
		if verbose: print("points-to-polygon:", polygon) #debug
		#if verbose: print(polygon[1])
		return polygon

	def find_convex_hull(self, A:list) -> list: 
		'''Recursively breaks down a sorted-by-x-value set of points A. 
		Returns a clockwise list of points that forms a convex hull around the exterior of A.'''
		n = len(A)
		#if verbose: print(f"find_convex_hull called. n: {n} A:{A}\n\n") #debug
		assert(n>0)
		#BASE CASE
		if n == 1: 
			#if verbose: print("returning A.") #debug
			return A

		#RECURSIVE CASE
		mid = int(n/2)
		left_slice = A[:mid]
		left_hull = self.find_convex_hull(left_slice)
		right_slice = A[mid:]
		right_hull = self.find_convex_hull(right_slice)
		return self.merge(left_hull, right_hull) 
	
	def find_upper_tangent(self, L:list, R:list ) -> tuple:	#verified for simple case
		'''finds upper common tangent of two hulls. returns a tuple: (index of Left tangent intersect, index of Right tangent intersect)'''
		l_n = len(L)
		r_n = len(R)
		l_i = self.rightmost(L)
		r_i = 0
		s = self.slope(L[l_i], R[r_i])

		l_tan = False
		r_tan = False

		while not (l_tan and r_tan):
			while not l_tan:
				s = self.slope(L[l_i], R[r_i]) 			#get slope
				l_i_new = self.prev(l_i, l_n) 			#get counter-clockwise index of Left
				s_new = self.slope(L[l_i_new], R[r_i])	#get new slope
				if s_new < s:							#if slope decreased: 
					s = s_new								#keep new point
					l_i = l_i_new							#and keep new index
					l_tan = False						
					r_tan = False
				else: 
					l_tan = True						#break

			while not r_tan:
				s = self.slope(L[l_i], R[r_i]) 			#get slope
				r_i_new = self.next(r_i, r_n) 			#get clockwise index of Right
				s_new = self.slope(L[l_i], R[r_i_new])	#get new slope
				if s_new > s:							#if slope increased:
					s = s_new								#keep new point
					r_i = r_i_new							#and keep new index
					l_tan = False						
					r_tan = False
				else: 
					r_tan = True						#break

		return (l_i, r_i)
	
	def find_lower_tangent(self, L:list, R:list ) -> tuple: #verified for simple case
		'''finds lower common tangent of two hulls. returns a tuple: (index of Left tangent intersect, index of Right tangent intersect)'''
		l_n = len(L)
		r_n = len(R)
		l_i = self.rightmost(L)
		r_i = 0
		s = self.slope(L[l_i], R[r_i])

		l_tan = False
		r_tan = False

		while not (l_tan and  r_tan):
			while not l_tan:
				s = self.slope(L[l_i], R[r_i]) 			#get slope
				l_i_new = self.next(l_i, l_n) 			#get clockwise index of Left
				s_new = self.slope(L[l_i_new], R[r_i])	#get new slope
				if s_new > s:							#if slope increased:
					s = s_new								#keep new point
					l_i = l_i_new							#and keep new index
					l_tan = False						
					r_tan = False
				else: 
					l_tan = True						#break

			while not r_tan:
				s = self.slope(L[l_i], R[r_i]) 			#get slope
				r_i_new = self.prev(r_i, r_n) 			#get counter-clockwise index of Right
				s_new = self.slope(L[l_i], R[r_i_new])	#get new slope
				if s_new < s:							#if slope decreased:
					s = s_new								#keep new point
					r_i = r_i_new							#and keep new index
					l_tan = False						
					r_tan = False
				else: 
					r_tan = True						#break

		return (l_i, r_i)

	def merge(self, L:list, R:list) -> list:	#verified for simple case
		'''combines two convex hulls into a single hull,
		by finding the upper and lower tangent between two lists.
		returns a single hull, represented by a point list in clockwise order.
		Also is responsible for displaying lines'''
		assert(type(L[0]) == type(R[0]) == QPointF)

		left_hull = self.points_to_polygon(L)
		if verbose: print("left_hull: ", L)		#debug
		right_hull = self.points_to_polygon(R)
		if verbose: print("right_hull: ", R) 	#debug
		self.updateLeftHull(left_hull, BLUE)
		self.updateRightHull(right_hull, GREEN)

		upp_tan = self.find_upper_tangent(L, R)
		if verbose: print("upp_tan: ", upp_tan)	#debug
		self.updateUpperTangent(QLineF(L[upp_tan[0]], R[upp_tan[1]]), RED)

		low_tan = self.find_lower_tangent(L, R)
		if verbose: print("low_tan: ", low_tan)	#debug
		self.updateLowerTangent(QLineF(L[low_tan[0]], R[low_tan[1]]), RED)

		#we piece together the new hull from three parts: 
			#the upper left half from the leftmost to upper tangent, then
			#the right from the upper right tangent to the lower right tangent, then
			#the lower left half from the lower left tangent to the leftmost point
		
		ul = L[:upp_tan[0]+1]
		
		if(low_tan[1] == 0): 
			#case: lower right tangent is R[0]
			if len(R) == 1: 	r = [R[0]]
			else: 				r = R[upp_tan[1]:] + [R[0]] 
		else:
			r = R[upp_tan[1]:low_tan[1]+1] 

		if(low_tan[0] == 0):
			ll = []
		else:
			ll = L[low_tan[0]:]

		hull = ul + r + ll
		#SHOW MERGED HULL
		self.updateRightHull(right_hull, WHITE)
		self.updateLeftHull(hull, BLACK)
	
		return hull

	def slope(self, a:QPointF, b:QPointF )-> float: #verified
		'''returns the slope from point a to point b.''' 
		run = b.x() - a.x()
		rise = b.y() - a.y()
		assert(run != 0)
		return rise/run
	

	def next(self, i:int, n:int) -> int: #verified
		'''returns the index of the next clockwise element'''
		return (i+1)%n
	
	def prev(self, i:int, n:int) -> int: #verified
		'''returns the index of the next counterclockwise (previous) element'''
		return (i-1)%n

	def rightmost(self, A:list) -> int: #verified
		'''returns the index of the max x value in a list of QPointF-s.'''
		assert(type(A[0]) == QPointF)
		max_i = 0
		max_x = float('-inf')
		for i in range(len(A)):
			if A[i].x() > max_x: 
				max_x = A[i].x()
				max_i = i
		
		return max_i
	

	#NOTE: because our hull lists start with the leftmost element, a leftmost() function is unnecessary.




	#DEBUG
	def test(self):
		if verbose: print("DEBUGGING TESTS:\n")
		#debug tests
		import random
		import PyQt5.QtCore
		#random.seed(69)
		test_points = [QPointF(random.randrange(-10, 10), random.randrange(-10, 10)) for i in range(10)]
		if verbose: print(test_points)
		if verbose: print("rightmost index: ", self.rightmost(test_points))
		
		test_s = self.slope(PyQt5.QtCore.QPointF(-1, -1), 
					  PyQt5.QtCore.QPointF(1, 1))
		
		if verbose: print("slope: ", test_s)

		line = QLineF(PyQt5.QtCore.QPointF(-1, -1), 
					  PyQt5.QtCore.QPointF(1, 1))
		#val = float(line.dx)
		#if verbose: print(val)

		#test_hull_l = [PyQt5.QtCore.QPointF(-3, 0), PyQt5.QtCore.QPointF(-2, 1), PyQt5.QtCore.QPointF(-1, -1)]
		#test_hull_r = [PyQt5.QtCore.QPointF(1, 0), PyQt5.QtCore.QPointF(2, 2), PyQt5.QtCore.QPointF(3, -1)]
		test_hull_l = [PyQt5.QtCore.QPointF(-1, 0)]
		test_hull_r = [PyQt5.QtCore.QPointF(1, 0)]
		if verbose: print("merged:", self.merge(test_hull_l, test_hull_r))

		test_ptp = [PyQt5.QtCore.QPointF(-0.5091489370403409,  0.0000000000000000), 
					PyQt5.QtCore.QPointF(-0.4097529253207578,  0.1233456790123456), 
					PyQt5.QtCore.QPointF( 0.1234567890123456,  0.2345678902345678), 
					PyQt5.QtCore.QPointF( 0.8338984059562768, -0.4069138782144859), 
					PyQt5.QtCore.QPointF( 0.0000000000000000, -0.9069138782144859)]

		self.points_to_polygon(test_ptp)

		#if verbose: print("convex_hull:", self.find_convex_hull(test_points))

		if verbose: print("END DEBUG TESTS\n\n")




if debug: 
	solver = ConvexHullSolver()
	solver.test()