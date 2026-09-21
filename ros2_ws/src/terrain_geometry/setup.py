from glob import glob
from setuptools import setup
setup(name='terrain_geometry', version='0.1.0', packages=['terrain_geometry'],
      data_files=[('share/ament_index/resource_index/packages', ['resource/terrain_geometry']),
                  ('share/terrain_geometry', ['package.xml'])] +
                 [('share/terrain_geometry/' + d, glob(d + '/*')) for d in ['launch', 'config', 'rviz']],
      install_requires=['setuptools', 'numpy'], zip_safe=True,
      maintainer='mrknowZ', maintainer_email='alisherhaderi5@gmail.com',
      description='Passive local terrain geometry mapping', license='Apache-2.0',
      tests_require=['pytest'], entry_points={'console_scripts': [
          'terrain_mapper = terrain_geometry.node:main',
          'hercules_lidar_readonly = terrain_geometry.hercules_readonly:main']})
