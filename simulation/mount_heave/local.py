"""H039 targeted phase, speed, stiffness, damping and guide-limit checks."""
from grid import batch, options, screen, write


def design():
    points = [('phase',.25,.10,.93,i/20) for i in range(1790,1881)]
    points += [('speed',.25,.10,i/200,91.5) for i in range(160,188)]
    points += [('map',i/200,j/100,.93,91.5) for i in range(36,53) for j in range(10,21)]
    points += [('damping',.25,j/1000,.93,91.5) for j in range(100,161)]
    points += [('travel',i/200,.25,.80,180) for i in range(50,71)]
    settings, jobs = [], []
    for stage,r,z,u,d in points:
        row = screen(r,z,u)
        settings.append(dict(group=stage,phase_deg=d,**row))
        if row['status']=='admit':
            jobs.append((stage,r,z,u,d))
    return settings,jobs


if __name__=='__main__':
    args = options()
    settings,jobs = design()
    batch(args.out,jobs,args.workers,args.parent)
    write(args.out/'screen.csv',settings)
