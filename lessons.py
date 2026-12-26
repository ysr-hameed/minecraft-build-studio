title='Modern Pool House'
subtitle='9 × 5 shell   /   11 × 10 including the roof and pool'
# One tuple per shot in build.py. Use simple, countable instructions.
steps=[
('Foundation','Face the front. Mark a 9 × 5 outline.','Lay two rows of 9. Fill the sides with 3 each. Count corners once.'),
('Oak floor','Fill the 7 × 3 opening with oak planks.','Place three rows of 7 flush with the rim. The outside stays 9 × 5.'),
('Right posts','Stack 4 white concrete above each right corner.','Leave 3 empty spaces between the posts along the side.'),
('Left posts','Repeat on both left corners.','Check all four posts are 4 high above the floor.'),
('Back wall','Stand stripped oak logs upright across the back.','Use 4 rows of 7 between the posts. Keep the ends facing up.'),
('Left window','Fill the left side with gray stained glass blocks.','Use 4 rows of 3. Leave the corner posts exposed.'),
('Right window','Repeat the 3 × 4 glass panel on the right.','Use full glass blocks so the sides sit flush.'),
('Doorway','Count from the left front post as column 1.','Fill columns 5, 7 and 8 with stripped oak logs. In column 6 fill only rows 3 and 4.'),
('Front window','Fill columns 2 to 4 with gray stained glass.','Place 4 rows of 3. Keep the 1 × 2 entrance in column 6 clear.'),
('Shadow line','Run black concrete across the front above the posts.','Use one row of 9 directly above the wall, including both ends.'),
('Roof lights','Fill the remaining 9 × 4 roof with white concrete.','In row 3 from the back, use sea lanterns in columns 3 and 7.'),
('Canopy','Lay two rows of 11 bottom quartz slabs.','Centre one on the black beam. Extend the second row toward you.'),
('Side trim','Continue each outer slab edge back 4 spaces.','Use temporary support as needed. Remove supports after placement.'),
('Deck and steps','Add 2 rows of 9 spruce planks level with the floor.','Add 3 bottom quartz slabs one level down, aligned to columns 6–8.'),
('Garden','Place azalea leaves on the rear deck row in columns 1–4.','Top columns 1–2 with flowering leaves. Light front columns 4 and 9.'),
('Pool','Dig a 4 × 3 pool in front of deck columns 1–4.','Dig one block down. Replace the floor as shown. Add 12 water sources.')]
names={10107:'White concrete',10161:'Oak planks',10519:'Stripped oak log',10555:'Gray stained glass',10458:'Black concrete',10174:'Sea lantern',10237:'Quartz slab',9975:'Spruce planks',28673:'Azalea leaves',28674:'Flowering azalea leaves',16541:'Lantern',10382:'Water source',10011:'Blue concrete',10194:'Dirt path',10020:'Spruce fence'}
# Keys are one-based lesson numbers. For Y layers, bounds are xMin,zMin,xMax,zMax.
# For Z elevations the vertical coordinate is -y so rows read from top to bottom.
diagrams={
 1:('Foundation and floor','Y',0,(-4,-2,4,2),'Nine columns by five rows. The entrance faces the bottom edge.'),
 8:('Front elevation','Z',2,(-4,-4,4,-1),'Column 6 stays open on the lower two rows. Posts are included.'),
 11:('The roof from above','Y',5,(-4,-2,4,2),'The black row faces the entrance. Insert lights in row 3, columns 3 and 7.'),
 16:('Pool lining  /  below the water','Y',-2,(-4,5,-1,7),'Dig one block down, then replace the floor. Put lights at both ends of row 2.')}
