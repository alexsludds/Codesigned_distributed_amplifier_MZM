"""score and ring test of one design with the settings of polish3.py: ringq.py FILE JUNCTION"""
import sys, os, time; f, jf = sys.argv[1:3]; os.environ["JFAM"] = os.path.abspath(jf); sys.argv = ["polish3.py", f, "x", "0"]; s = open("polish3.py").read(); s = s[:s.rindex('if __name__ == "__main__":')]; t = time.time(); exec(s); c, m = ev(X0); print(f, round(c, 3), m, "%.0f s" % (time.time()-t))
