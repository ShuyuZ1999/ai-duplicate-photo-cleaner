from setuptools import setup, find_packages

setup(
    name="ai-duplicate-photo-cleaner",
    version="1.0.0",
    description="AI-powered duplicate photo cleaner using perceptual hashing & deep learning embeddings",
    author="Shuyu Zhang",
    author_email="shuyuzhang@users.noreply.github.com",
    url="https://github.com/ShuyuZ1999/ai-duplicate-photo-cleaner",
    packages=find_packages(),
    install_requires=[
        "torch>=2.0.0",
        "torchvision>=0.15.0",
        "Pillow>=10.0.0",
        "imagehash>=4.3.1",
        "scikit-learn>=1.3.0",
        "numpy>=1.24.0",
        "rich>=13.0.0",
        "click>=8.1.0",
        "send2trash>=1.8.0",
        "jinja2>=3.1.0",
    ],
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "photo-cleaner=main:cli",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Multimedia :: Graphics",
    ],
)
